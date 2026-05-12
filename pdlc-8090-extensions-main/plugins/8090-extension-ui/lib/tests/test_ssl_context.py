"""Tests for the ssl_context module."""

from __future__ import annotations

import ssl
import subprocess
import threading
from unittest.mock import MagicMock, call, patch


from ssl_context import (
    SSL_CONTEXT,
    _find_ca_file,
    _load_macos_keychain_certs,
    create_ssl_context,
    get_ssl_context,
)


class TestSSLContextCreation:
    def test_returns_ssl_context(self):
        ctx = create_ssl_context()
        assert isinstance(ctx, ssl.SSLContext)

    def test_module_level_context_delegates_to_real_context(self):
        ctx = get_ssl_context()
        assert isinstance(ctx, ssl.SSLContext)
        assert SSL_CONTEXT.verify_mode == ctx.verify_mode

    def test_get_ssl_context_returns_same_instance_across_threads(self):
        import ssl_context as _mod

        sentinel = MagicMock(spec=ssl.SSLContext)
        original = _mod._SSL_CONTEXT
        _mod._SSL_CONTEXT = None
        try:
            with patch.object(
                _mod, "create_ssl_context", return_value=sentinel
            ) as mock_create:
                results: list[ssl.SSLContext] = []
                barrier = threading.Barrier(4)

                def worker():
                    barrier.wait()
                    results.append(get_ssl_context())

                threads = [threading.Thread(target=worker) for _ in range(4)]
                for t in threads:
                    t.start()
                for t in threads:
                    t.join()

                assert all(r is sentinel for r in results)
                mock_create.assert_called_once()
        finally:
            _mod._SSL_CONTEXT = original

    def test_verify_mode_is_cert_required(self):
        ctx = create_ssl_context()
        assert ctx.verify_mode == ssl.CERT_REQUIRED

    def test_check_hostname_enabled(self):
        ctx = create_ssl_context()
        assert ctx.check_hostname is True


class TestFindCaFile:
    def test_env_var_takes_precedence(self, tmp_path):
        cert_file = tmp_path / "ca-bundle.crt"
        cert_file.write_text("PEM DATA")
        with patch.dict("os.environ", {"SSL_CERT_FILE": str(cert_file)}):
            assert _find_ca_file() == str(cert_file)

    def test_requests_ca_bundle_env(self, tmp_path):
        cert_file = tmp_path / "ca-bundle.crt"
        cert_file.write_text("PEM DATA")
        env = {
            "SSL_CERT_FILE": "",
            "REQUESTS_CA_BUNDLE": str(cert_file),
            "CURL_CA_BUNDLE": "",
        }
        with patch.dict("os.environ", env, clear=False):
            assert _find_ca_file() == str(cert_file)

    def test_env_var_missing_file_skipped(self):
        env = {"SSL_CERT_FILE": "/nonexistent/cert.pem"}
        with patch.dict("os.environ", env):
            result = _find_ca_file()
            assert result != "/nonexistent/cert.pem"

    def test_certifi_used_when_available(self, tmp_path):
        cert_file = tmp_path / "certifi-bundle.pem"
        cert_file.write_text("PEM DATA")

        mock_certifi = type(
            "certifi", (), {"where": staticmethod(lambda: str(cert_file))}
        )

        env = {"SSL_CERT_FILE": "", "REQUESTS_CA_BUNDLE": "", "CURL_CA_BUNDLE": ""}
        with (
            patch.dict("os.environ", env, clear=False),
            patch.dict("sys.modules", {"certifi": mock_certifi}),
        ):
            assert _find_ca_file() == str(cert_file)

    def test_falls_back_to_known_paths(self):
        env = {"SSL_CERT_FILE": "", "REQUESTS_CA_BUNDLE": "", "CURL_CA_BUNDLE": ""}
        with (
            patch.dict("os.environ", env, clear=False),
            patch.dict("sys.modules", {"certifi": None}),
        ):
            result = _find_ca_file()
            if result is not None:
                import os

                assert os.path.isfile(result)


class TestLoadMacosKeychainCerts:
    def test_noop_on_non_darwin(self):
        ctx = MagicMock()
        with patch("ssl_context.sys") as mock_sys:
            mock_sys.platform = "linux"
            _load_macos_keychain_certs(ctx)
        ctx.load_verify_locations.assert_not_called()

    def test_loads_certs_from_keychain(self):
        pem_data = "-----BEGIN CERTIFICATE-----\nFAKE\n-----END CERTIFICATE-----"
        ctx = MagicMock()
        ctx.cert_store_stats.return_value = {"x509_ca": 5}
        completed = subprocess.CompletedProcess(
            args=[],
            returncode=0,
            stdout=pem_data,
            stderr="",
        )
        with (
            patch("ssl_context.sys") as mock_sys,
            patch("ssl_context.os.path.exists", return_value=True),
            patch("ssl_context.subprocess.run", return_value=completed),
        ):
            mock_sys.platform = "darwin"
            _load_macos_keychain_certs(ctx)
        ctx.load_verify_locations.assert_called()
        loaded_pem = ctx.load_verify_locations.call_args_list[0]
        assert loaded_pem == call(cadata=pem_data)

    def test_skips_missing_keychain(self, tmp_path):
        ctx = MagicMock()
        with (
            patch("ssl_context.sys") as mock_sys,
            patch("ssl_context.os.path.exists", return_value=False),
            patch("ssl_context.subprocess.run") as mock_run,
        ):
            mock_sys.platform = "darwin"
            _load_macos_keychain_certs(ctx)
        mock_run.assert_not_called()

    def test_handles_security_command_failure(self):
        ctx = MagicMock()
        completed = subprocess.CompletedProcess(
            args=[],
            returncode=1,
            stdout="",
            stderr="error",
        )
        with (
            patch("ssl_context.sys") as mock_sys,
            patch("ssl_context.os.path.exists", return_value=True),
            patch("ssl_context.subprocess.run", return_value=completed),
        ):
            mock_sys.platform = "darwin"
            _load_macos_keychain_certs(ctx)
        ctx.load_verify_locations.assert_not_called()

    def test_handles_timeout(self):
        ctx = MagicMock()
        with (
            patch("ssl_context.sys") as mock_sys,
            patch("ssl_context.os.path.exists", return_value=True),
            patch(
                "ssl_context.subprocess.run",
                side_effect=subprocess.TimeoutExpired("cmd", 10),
            ),
        ):
            mock_sys.platform = "darwin"
            _load_macos_keychain_certs(ctx)
        ctx.load_verify_locations.assert_not_called()

    def test_handles_ssl_error_on_bad_pem(self):
        ctx = MagicMock()
        ctx.load_verify_locations.side_effect = ssl.SSLError("bad PEM")
        completed = subprocess.CompletedProcess(
            args=[],
            returncode=0,
            stdout="NOT VALID PEM",
            stderr="",
        )
        with (
            patch("ssl_context.sys") as mock_sys,
            patch("ssl_context.os.path.exists", return_value=True),
            patch("ssl_context.subprocess.run", return_value=completed),
        ):
            mock_sys.platform = "darwin"
            _load_macos_keychain_certs(ctx)


class TestCreateSSLContextFallback:
    def test_loads_ca_file_when_default_empty(self, tmp_path):
        cert_file = tmp_path / "ca.pem"
        cert_file.write_text("PEM DATA")

        with (
            patch("ssl_context._find_ca_file", return_value=str(cert_file)),
            patch("ssl_context._load_macos_keychain_certs"),
            patch("ssl.create_default_context") as mock_ctx,
        ):
            mock_instance = mock_ctx.return_value
            mock_instance.cert_store_stats.return_value = {"x509_ca": 0}
            create_ssl_context()
            mock_instance.load_verify_locations.assert_called_once_with(str(cert_file))

    def test_skips_ca_file_fallback_when_certs_loaded(self):
        with (
            patch("ssl.create_default_context") as mock_ctx,
            patch("ssl_context._find_ca_file") as mock_find,
            patch("ssl_context._load_macos_keychain_certs"),
        ):
            mock_instance = mock_ctx.return_value
            mock_instance.cert_store_stats.return_value = {"x509_ca": 142}
            create_ssl_context()
            mock_find.assert_not_called()

    def test_always_calls_keychain_loader(self):
        with (
            patch("ssl.create_default_context") as mock_ctx,
            patch("ssl_context._load_macos_keychain_certs") as mock_kc,
        ):
            mock_instance = mock_ctx.return_value
            mock_instance.cert_store_stats.return_value = {"x509_ca": 142}
            create_ssl_context()
            mock_kc.assert_called_once_with(mock_instance)

    def test_no_ca_file_found_still_tries_keychain(self):
        with (
            patch("ssl.create_default_context") as mock_ctx,
            patch("ssl_context._find_ca_file", return_value=None),
            patch("ssl_context._load_macos_keychain_certs") as mock_kc,
        ):
            mock_instance = mock_ctx.return_value
            mock_instance.cert_store_stats.return_value = {"x509_ca": 0}
            result = create_ssl_context()
            assert result is mock_instance
            mock_kc.assert_called_once_with(mock_instance)
