#!/usr/bin/env node
/**
 * Sync ProseMirror JSON content to the 8090 TipTap collaborative editor
 * via the Yjs/y-websocket protocol.
 *
 * Usage:
 *   node yjs-sync.mjs \
 *     --ws-url wss://api.factory.8090.dev/ws \
 *     --room "project/{pid}/requirements_document/{did}" \
 *     --token <cognito-jwt> \
 *     --pm-json-file /path/to/prosemirror.json \
 *     [--org-id <organization-id>] \
 *     [--timeout 15000]
 *
 * Exit codes:
 *   0 = success (synced)
 *   1 = error (see stderr)
 */

import { readFileSync } from "fs";
import { WebsocketProvider } from "y-websocket";
import { TiptapTransformer } from "@hocuspocus/transformer";
import * as Y from "yjs";
import WebSocket from "ws";

import Document from "@tiptap/extension-document";
import Paragraph from "@tiptap/extension-paragraph";
import Text from "@tiptap/extension-text";
import Heading from "@tiptap/extension-heading";
import Table from "@tiptap/extension-table";
import TableRow from "@tiptap/extension-table-row";
import TableCell from "@tiptap/extension-table-cell";
import TableHeader from "@tiptap/extension-table-header";
import CodeBlock from "@tiptap/extension-code-block";
import BulletList from "@tiptap/extension-bullet-list";
import OrderedList from "@tiptap/extension-ordered-list";
import ListItem from "@tiptap/extension-list-item";
import Blockquote from "@tiptap/extension-blockquote";
import HorizontalRule from "@tiptap/extension-horizontal-rule";
import Bold from "@tiptap/extension-bold";
import Italic from "@tiptap/extension-italic";
import Code from "@tiptap/extension-code";
import Link from "@tiptap/extension-link";
import Image from "@tiptap/extension-image";

const EXTENSIONS = [
  Document, Paragraph, Text, Heading,
  Table, TableRow, TableCell, TableHeader,
  CodeBlock, BulletList, OrderedList, ListItem,
  Blockquote, HorizontalRule,
  Bold, Italic, Code, Link, Image,
];

const BROWSER_USER_AGENT =
  "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) " +
  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

function parseArgs(argv) {
  const args = {};
  for (let i = 2; i < argv.length; i += 2) {
    const key = argv[i].replace(/^--/, "").replace(/-/g, "_");
    args[key] = argv[i + 1];
  }
  return args;
}

function encodeBase64UrlNoPad(str) {
  return Buffer.from(str)
    .toString("base64")
    .replace(/\+/g, "-")
    .replace(/\//g, "_")
    .replace(/=+$/g, "");
}

async function main() {
  const args = parseArgs(process.argv);
  const wsUrl = args.ws_url;
  const room = args.room;
  const token = args.token;
  const pmJsonFile = args.pm_json_file;
  const orgId = args.org_id || "";
  const timeoutMs = parseInt(args.timeout || "15000", 10);

  if (!wsUrl || !room || !token || !pmJsonFile) {
    process.stderr.write(
      "Required: --ws-url, --room, --token, --pm-json-file\n"
    );
    process.exit(1);
  }

  const pmJson = JSON.parse(readFileSync(pmJsonFile, "utf8"));

  // Build a Yjs doc from the ProseMirror JSON
  const localDoc = TiptapTransformer.toYdoc(pmJson, "default", EXTENSIONS);
  const localUpdate = Y.encodeStateAsUpdate(localDoc);
  localDoc.destroy();

  // Connect to the 8090 collaborative server
  const encodedToken = encodeBase64UrlNoPad(token);
  const params = orgId ? { organization_id: orgId } : {};

  const ydoc = new Y.Doc();

  const provider = new WebsocketProvider(wsUrl, room, ydoc, {
    connect: false,
    disableBc: true,
    maxBackoffTime: 2500,
    params,
    protocols: [
      "sofa-ws-protocol",
      `base64.websocket.bearer.${encodedToken}`,
    ],
    WebSocketPolyfill: class extends WebSocket {
      constructor(url, protocols) {
        super(url, protocols, {
          headers: {
            "User-Agent": BROWSER_USER_AGENT,
            Origin: "https://factory.8090.ai",
          },
          perMessageDeflate: false,
        });
      }
    },
  });

  const timer = setTimeout(() => {
    process.stderr.write("Timeout waiting for sync\n");
    provider.destroy();
    ydoc.destroy();
    process.exit(1);
  }, timeoutMs);

  provider.on("sync", (synced) => {
    if (!synced) return;

    // Apply our content update after initial sync
    Y.applyUpdate(ydoc, localUpdate);

    // Wait briefly for the update to propagate to the server
    setTimeout(() => {
      clearTimeout(timer);
      provider.destroy();
      ydoc.destroy();
      process.stdout.write("synced\n");
      process.exit(0);
    }, 1500);
  });

  provider.on("connection-error", (event) => {
    clearTimeout(timer);
    process.stderr.write(`Connection error: ${event.message || event}\n`);
    provider.destroy();
    ydoc.destroy();
    process.exit(1);
  });

  provider.connect();
}

main().catch((err) => {
  process.stderr.write(`Fatal: ${err.message}\n`);
  process.exit(1);
});
