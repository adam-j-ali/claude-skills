#!/usr/bin/env node
// Prints the prose a .ts/.tsx/.js/.jsx file shows people, for voice-check.py's source mode.
//
// Usage: node voice-extract.cjs <file>...   ->  one JSON object on stdout: { "<file>": [unit, ...] }
// A unit is { line, kind, text, attr?, call? }:
//   kind "jsx"    the rendered text of an element that holds prose, its inline children flattened in
//                 ({expr} becomes "X", {" "} a space), so a sentence split across <strong> or <Link> reads whole
//   kind "attr"   a string attribute (alt, title, aria-label, placeholder...) with its name
//   kind "string" a string or template literal anywhere else, with the function it's passed to if any
// Comments never appear: they aren't in the syntax tree. TypeScript comes from the nearest node_modules
// above the first file, else VOICE_CHECK_TS (a path to the typescript package).
"use strict";
const fs = require("fs");
const path = require("path");

function loadTypeScript(start) {
  let dir = path.dirname(path.resolve(start));
  for (;;) {
    const candidate = path.join(dir, "node_modules", "typescript");
    if (fs.existsSync(candidate)) return require(candidate);
    const up = path.dirname(dir);
    if (up === dir) break;
    dir = up;
  }
  if (process.env.VOICE_CHECK_TS) return require(process.env.VOICE_CHECK_TS);
  throw new Error("typescript not found above " + start + "; set VOICE_CHECK_TS");
}

const ENTITIES = {
  "&mdash;": "—", "&ndash;": "–", "&apos;": "'", "&rsquo;": "’", "&lsquo;": "‘",
  "&ldquo;": "“", "&rdquo;": "”", "&quot;": '"', "&amp;": "&", "&nbsp;": " ", "&hellip;": "…",
  "&lt;": "<", "&gt;": ">", "&middot;": "·", "&copy;": "©", "&rarr;": "→", "&larr;": "←",
};
function decode(text) {
  return text
    .replace(/&[a-z]+;/gi, (m) => (m.toLowerCase() in ENTITIES ? ENTITIES[m.toLowerCase()] : m))
    .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n)))
    .replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)));
}

// JSX's own whitespace rule, close enough for reading: lines are trimmed and joined by one space.
function jsxWhitespace(raw) {
  return raw.replace(/\s*\n\s*/g, " ");
}

function main(files) {
  if (!files.length) {
    process.stderr.write("usage: voice-extract.cjs <file>...\n");
    process.exit(2);
  }
  const ts = loadTypeScript(files[0]);
  const out = {};
  for (const file of files) {
    const source = fs.readFileSync(file, "utf8");
    const kind = /\.tsx$/i.test(file) ? ts.ScriptKind.TSX
      : /\.jsx$/i.test(file) ? ts.ScriptKind.JSX
      : /\.(js|mjs|cjs)$/i.test(file) ? ts.ScriptKind.JS
      : ts.ScriptKind.TS;
    const sf = ts.createSourceFile(file, source, ts.ScriptTarget.Latest, true, kind);
    const units = [];
    const inlined = new Set();
    const lineOf = (node) => sf.getLineAndCharacterOfPosition(node.getStart(sf)).line + 1;

    const isProseText = (node) => ts.isJsxText(node) && /[A-Za-z]{2}/.test(node.text);
    const hasDirectProse = (node) => node.children && node.children.some(isProseText);

    function flatten(node) {
      let text = "";
      for (const child of node.children || []) {
        if (ts.isJsxText(child)) text += jsxWhitespace(decode(child.text));
        else if (ts.isJsxExpression(child)) {
          const e = child.expression;
          if (!e) continue;
          if (ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e)) {
            text += e.text;
            inlined.add(e);
          } else text += "X";
        } else if (ts.isJsxElement(child) || ts.isJsxFragment(child)) text += flatten(child);
        else if (ts.isJsxSelfClosingElement(child)) text += " ";
      }
      return text;
    }

    function templateText(node) {
      if (ts.isNoSubstitutionTemplateLiteral(node)) return node.text;
      let text = node.head.text;
      for (const span of node.templateSpans) text += "X" + span.literal.text;
      return text;
    }

    function calleeName(node) {
      // the function a literal is passed to: "console.log", "toast.error", "new Error"
      let p = node.parent;
      while (p && (ts.isBinaryExpression(p) || ts.isParenthesizedExpression(p) || ts.isConditionalExpression(p))) p = p.parent;
      if (!p) return undefined;
      if (ts.isCallExpression(p) || ts.isNewExpression(p)) {
        const name = p.expression.getText(sf);
        return ts.isNewExpression(p) ? "new " + name : name;
      }
      if (ts.isTaggedTemplateExpression(p)) return "tag:" + p.tag.getText(sf);
      return undefined;
    }

    function skipLiteral(node) {
      const p = node.parent;
      if (!p) return true;
      if (ts.isImportDeclaration(p) || ts.isExportDeclaration(p) || ts.isExternalModuleReference(p)) return true;
      if (ts.isLiteralTypeNode(p) || ts.isImportTypeNode?.(p)) return true;
      if ((ts.isPropertyAssignment(p) || ts.isPropertySignature?.(p) || ts.isEnumMember(p)) && p.name === node) return true;
      if (ts.isElementAccessExpression(p) && p.argumentExpression === node) return true;
      if (ts.isJsxAttribute(p)) return true; // handled as an attribute
      if (ts.isTaggedTemplateExpression(p)) return true;
      return false;
    }

    function visit(node, insideFlattened) {
      if (!insideFlattened && (ts.isJsxElement(node) || ts.isJsxFragment(node)) && hasDirectProse(node)) {
        const text = flatten(node).trim();
        if (text) units.push({ line: lineOf(node), kind: "jsx", text });
        ts.forEachChild(node, (c) => visit(c, true));
        return;
      }
      if (ts.isJsxAttribute(node) && node.initializer) {
        const init = node.initializer;
        const value = ts.isStringLiteral(init) ? init.text
          : ts.isJsxExpression(init) && init.expression && (ts.isStringLiteral(init.expression) || ts.isNoSubstitutionTemplateLiteral(init.expression))
            ? init.expression.text : undefined;
        if (value !== undefined) {
          if (ts.isJsxExpression(init)) inlined.add(init.expression);
          units.push({ line: lineOf(node), kind: "attr", attr: node.name.getText(sf), text: value });
        }
      }
      if ((ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node) || ts.isTemplateExpression(node))
          && !inlined.has(node) && !skipLiteral(node)) {
        const text = ts.isStringLiteral(node) ? node.text : templateText(node);
        if (/\s/.test(text) && /[A-Za-z]{2}/.test(text)) {
          units.push({ line: lineOf(node), kind: "string", text, call: calleeName(node) });
        }
        if (ts.isTemplateExpression(node)) {
          // a literal inside ${...} is its own string
          for (const span of node.templateSpans) visit(span.expression, insideFlattened);
          return;
        }
      }
      ts.forEachChild(node, (c) => visit(c, insideFlattened));
    }
    visit(sf, false);
    out[file] = units;
  }
  process.stdout.write(JSON.stringify(out));
}

main(process.argv.slice(2));
