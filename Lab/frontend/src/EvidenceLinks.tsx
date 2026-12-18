import { Link } from "react-router-dom";
import type { ReactNode } from "react";

export const sourceHref = (root: string, path: string) =>
  "/archives?" + new URLSearchParams({ root, path }).toString();

type SourceRoot = { id: string; path: string };

export function referenceHref(
  path: string,
  roots: SourceRoot[],
  defaultRoot?: string,
): string | null {
  const normalized = path.replaceAll("\\", "/");
  if (normalized.split("/").some((part) => part === "..")) return null;
  if (/^[a-z]:\//i.test(normalized)) {
    const matches = roots
      .map((root) => ({
        ...root,
        prefix: root.path.replaceAll("\\", "/").replace(/\/$/, "") + "/",
      }))
      .sort((a, b) => b.prefix.length - a.prefix.length);
    const root = matches.find((r) =>
      normalized.toLowerCase().startsWith(r.prefix.toLowerCase()),
    );
    return root
      ? sourceHref(root.id, normalized.slice(root.prefix.length))
      : null;
  }
  if (!defaultRoot || /^(?:\/|[a-z]+:)/i.test(normalized)) return null;
  return sourceHref(defaultRoot, normalized);
}

export function SourceLink({
  path,
  root = "casting_active",
  children,
}: {
  path: string;
  root?: string;
  children?: ReactNode;
}) {
  return <Link to={sourceHref(root, path)}>{children ?? path}</Link>;
}
