#!/usr/bin/env python3
"""Tests for project_config: 8090 URL parsing."""

import pytest

from project_config import parse_8090_url


# == URL Parser =============================================================


class TestParse8090Url:
    def test_standard_url_with_module(self):
        result = parse_8090_url("https://app.8090.ai/my-org/my-project/planner")
        assert result["org"] == "my-org"
        assert result["project"] == "my-project"
        assert result["url"] == "https://app.8090.ai/my-org/my-project"

    def test_url_without_module(self):
        result = parse_8090_url("https://app.8090.ai/acme/cool-project")
        assert result["org"] == "acme"
        assert result["project"] == "cool-project"

    def test_alternate_domain(self):
        result = parse_8090_url("https://factory.8090.ai/org/proj/foundry")
        assert result["org"] == "org"
        assert result["project"] == "proj"

    def test_trailing_slash(self):
        result = parse_8090_url("https://app.8090.ai/org/proj/")
        assert result["org"] == "org"
        assert result["project"] == "proj"

    def test_multiple_module_segments(self):
        result = parse_8090_url("https://app.8090.ai/org/proj/planner")
        assert result["project"] == "proj"

    def test_with_query_params(self):
        result = parse_8090_url("https://app.8090.ai/org/proj/planner?tab=board")
        assert result["org"] == "org"
        assert result["project"] == "proj"

    def test_whitespace_stripped(self):
        result = parse_8090_url("  https://app.8090.ai/org/proj  ")
        assert result["org"] == "org"

    def test_invalid_host_raises(self):
        with pytest.raises(ValueError, match="Not a recognized 8090 URL"):
            parse_8090_url("https://github.com/org/repo")

    def test_missing_project_segment_raises(self):
        with pytest.raises(ValueError, match="Cannot extract org/project"):
            parse_8090_url("https://app.8090.ai/only-org")

    def test_empty_path_raises(self):
        with pytest.raises(ValueError, match="Cannot extract org/project"):
            parse_8090_url("https://app.8090.ai/")

    def test_www_domain(self):
        result = parse_8090_url("https://www.8090.ai/org/proj/refinery")
        assert result["org"] == "org"
        assert result["project"] == "proj"

    # -- UUID-style URLs ---------------------------------------------------

    def test_project_uuid_url(self):
        url = "https://factory.8090.ai/project/80e8d2b8-d139-437a-95c2-d5bb54c5a914/common"
        result = parse_8090_url(url)
        assert result["project_id"] == "80e8d2b8-d139-437a-95c2-d5bb54c5a914"
        assert result["org"] == ""
        assert result["project"] == ""
        assert (
            result["url"]
            == "https://factory.8090.ai/project/80e8d2b8-d139-437a-95c2-d5bb54c5a914"
        )

    def test_project_uuid_url_with_planner(self):
        url = "https://factory.8090.ai/project/80e8d2b8-d139-437a-95c2-d5bb54c5a914/planner"
        result = parse_8090_url(url)
        assert result["project_id"] == "80e8d2b8-d139-437a-95c2-d5bb54c5a914"

    def test_project_uuid_url_no_suffix(self):
        url = "https://factory.8090.ai/project/80e8d2b8-d139-437a-95c2-d5bb54c5a914"
        result = parse_8090_url(url)
        assert result["project_id"] == "80e8d2b8-d139-437a-95c2-d5bb54c5a914"

    def test_project_uuid_url_app_domain(self):
        url = "https://app.8090.ai/project/2839feee-82e1-427f-9e10-6dae21bf136a/common"
        result = parse_8090_url(url)
        assert result["project_id"] == "2839feee-82e1-427f-9e10-6dae21bf136a"

    def test_org_slug_url_includes_empty_project_id(self):
        result = parse_8090_url("https://app.8090.ai/acme/my-project")
        assert result["project_id"] == ""
