import path from "node:path";

// web/ → Content Agent repo root
export const REPO_ROOT = path.resolve(process.cwd(), "..");
export const CONTENT_DIR = path.join(REPO_ROOT, "content");
export const SYSTEM_DIR = path.join(REPO_ROOT, "_system");
export const MEDIA_DIR = path.join(CONTENT_DIR, "_media");
export const RESEARCH_DIR = path.join(REPO_ROOT, "research");

// Optional mirror — set OBSIDIAN_MIRROR_DIR in .env to also copy saved content
// into an external folder (e.g. an Obsidian vault). Unset = mirror disabled.
const MIRROR_ROOT = process.env.OBSIDIAN_MIRROR_DIR || "";
export const MIRROR_CONTENT = MIRROR_ROOT ? path.join(MIRROR_ROOT, "Content") : "";
export const MIRROR_RESEARCH = MIRROR_ROOT ? path.join(MIRROR_ROOT, "Research") : "";

// type (frontmatter) → folder name trong content/.
// Loại: youtube | short | post (folder vẫn scripts/shorts/posts).
export const TYPE_DIRS: Record<string, string> = {
  youtube: "scripts",
  short: "shorts",
  post: "posts",
};

// type → folder name trong thư mục mirror ngoài (nếu bật).
export const MIRROR_DIRS: Record<string, string> = {
  youtube: "youtube",
  short: "shorts",
  post: "posts",
};

// Folder media của 1 item — PHẢI trùng transform safe() trong app/api/media/route.ts.
export function mediaDirFor(id: string): string {
  const safe = id.replace(/\//g, "__").replace(/[^a-zA-Z0-9._-]/g, "_");
  return path.join(MEDIA_DIR, safe);
}
