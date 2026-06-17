"use client";
import { useCallback, useEffect, useState } from "react";
import Link from "next/link";

type Account = { id: string; platform: string; name: string };

const TABS = [
  { href: "/inbox/messages", label: "Tin nhắn" },
  { href: "/inbox/comments", label: "Comment" },
];

function InboxNav({ active }: { active: string }) {
  return (
    <div className="flex gap-2 flex-wrap">
      {TABS.map((t) => (
        <Link
          key={t.href}
          href={t.href}
          className={`chip ${
            active === t.href ? "border-brand text-brand bg-surface" : ""
          }`}
        >
          {t.label}
        </Link>
      ))}
    </div>
  );
}

function Chevron() {
  return (
    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" className="opacity-50">
      <path d="M6 9l6 6 6-6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

function initial(s: string): string {
  const t = s.trim();
  return t ? t[0].toUpperCase() : "?";
}

// Zernio comment shapes are not fully typed — dig defensively.
type AnyObj = Record<string, unknown>;

function findCommentsArray(data: unknown): AnyObj[] {
  if (!data) return [];
  if (Array.isArray(data)) return data as AnyObj[];
  const d = data as AnyObj;
  // common containers
  for (const key of ["comments", "data", "items", "results", "edges"]) {
    const v = d[key];
    if (Array.isArray(v)) return v as AnyObj[];
    if (v && typeof v === "object") {
      const nested = findCommentsArray(v);
      if (nested.length) return nested;
    }
  }
  return [];
}

function pick(o: AnyObj, keys: string[]): string {
  for (const k of keys) {
    const v = o[k];
    if (typeof v === "string" && v.trim()) return v;
    if (v && typeof v === "object") {
      const nested = (v as AnyObj).name ?? (v as AnyObj).id ?? (v as AnyObj)._id;
      if (typeof nested === "string" && nested.trim()) return nested;
    }
  }
  return "";
}

function fmtTime(v: string): string {
  const d = new Date(v);
  if (isNaN(d.getTime())) return v;
  return d.toLocaleString("vi-VN");
}

export default function CommentsPage() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [platform, setPlatform] = useState("");
  const [accountId, setAccountId] = useState("");
  const [comments, setComments] = useState<AnyObj[]>([]);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  const [actionMsg, setActionMsg] = useState("");

  useEffect(() => {
    fetch("/api/accounts")
      .then((r) => r.json())
      .then((d) => setAccounts(d.accounts || []))
      .catch(() => {});
  }, []);

  // Lấy danh sách POST có comment → fetch comment THẬT từng post → gộp lại.
  const load = useCallback(async () => {
    setLoading(true);
    setErr("");
    try {
      const qs = new URLSearchParams();
      if (platform) qs.set("platform", platform);
      if (accountId) qs.set("accountId", accountId);
      const r = await fetch(`/api/inbox/comments?${qs.toString()}`);
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || "Không tải được comment");
      const posts = findCommentsArray(d.data).filter(
        (p) => Number((p as AnyObj).commentCount) > 0
      );
      const all: AnyObj[] = [];
      for (const post of posts) {
        const postId = pick(post, ["id", "_id"]);
        const accId = pick(post, ["accountId", "account_id"]) || accountId;
        const caption = pick(post, ["content", "caption", "text"]);
        if (!postId) continue;
        try {
          const cr = await fetch(
            `/api/inbox/comments?postId=${encodeURIComponent(postId)}${
              accId ? `&accountId=${encodeURIComponent(accId)}` : ""
            }`
          );
          const cd = await cr.json();
          const cs = findCommentsArray(cd.data);
          for (const c of cs) {
            all.push({ ...c, __postId: postId, __accountId: accId, __caption: caption });
          }
        } catch {
          /* bỏ qua post lỗi */
        }
      }
      // mới nhất lên đầu
      all.sort((a, b) => {
        const ta = new Date(pick(a, ["createdTime", "createdAt"])).getTime() || 0;
        const tb = new Date(pick(b, ["createdTime", "createdAt"])).getTime() || 0;
        return tb - ta;
      });
      setComments(all);
    } catch (e) {
      setErr((e as Error).message);
      setComments([]);
    } finally {
      setLoading(false);
    }
  }, [platform, accountId]);

  useEffect(() => {
    load();
  }, [load]);

  async function act(
    endpoint: string,
    body: AnyObj,
    okMsg: string
  ) {
    setActionMsg("");
    try {
      const r = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || "Lỗi");
      setActionMsg(okMsg);
    } catch (e) {
      setActionMsg((e as Error).message);
    }
  }

  function resolveAccountId(c: AnyObj): string {
    const fromComment =
      (typeof c.__accountId === "string" ? c.__accountId : "") ||
      pick(c, ["accountId", "account_id"]);
    return fromComment || accountId || accounts[0]?.id || "";
  }

  function onReply(c: AnyObj, postId: string, commentId: string) {
    const acc = resolveAccountId(c) || prompt("accountId để reply?") || "";
    if (!acc) return;
    const message = prompt("Nội dung reply?") || "";
    if (!message.trim()) return;
    act(
      "/api/inbox/comments/reply",
      { postId, commentId, accountId: acc, message },
      "Đã gửi reply."
    );
  }

  function onPrivate(c: AnyObj, postId: string, commentId: string) {
    const acc = resolveAccountId(c) || prompt("accountId?") || "";
    if (!acc) return;
    const message = prompt("Nội dung DM riêng?") || "";
    if (!message.trim()) return;
    act(
      "/api/inbox/comments/private-reply",
      { postId, commentId, accountId: acc, message },
      "Đã gửi DM riêng."
    );
  }

  const platforms = Array.from(new Set(accounts.map((a) => a.platform)));

  return (
    <div className="grid gap-4">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-bold text-ink">Comment</h1>
          <p className="text-sm text-muted mt-0.5">Bình luận trên các bài đăng đã kết nối.</p>
        </div>
        <InboxNav active="/inbox/comments" />
      </div>

      <div className="flex items-center gap-2 flex-wrap">
        <div className="chip flex items-center gap-1.5 !py-1.5 !px-3">
          <span className="text-muted">Nền tảng:</span>
          <select
            className="bg-transparent border-0 p-0 pr-1 text-ink font-semibold outline-none cursor-pointer appearance-none text-xs"
            value={platform}
            onChange={(e) => setPlatform(e.target.value)}
          >
            <option value="">Tất cả</option>
            {platforms.map((p) => (
              <option key={p} value={p}>
                {p}
              </option>
            ))}
          </select>
          <Chevron />
        </div>
        <div className="chip flex items-center gap-1.5 !py-1.5 !px-3">
          <span className="text-muted">Tài khoản:</span>
          <select
            className="bg-transparent border-0 p-0 pr-1 text-ink font-semibold outline-none cursor-pointer appearance-none text-xs max-w-44 truncate"
            value={accountId}
            onChange={(e) => setAccountId(e.target.value)}
          >
            <option value="">Tất cả</option>
            {accounts.map((a) => (
              <option key={a.id} value={a.id}>
                {a.name} ({a.platform})
              </option>
            ))}
          </select>
          <Chevron />
        </div>
        <button className="btn btn-primary !py-1.5 !text-xs" onClick={load} disabled={loading}>
          {loading ? "Đang tải…" : "Tải lại"}
        </button>
      </div>

      {err && <p className="text-brand text-sm">{err}</p>}
      {actionMsg && <p className="text-sm text-muted">{actionMsg}</p>}

      {loading && <p className="text-muted text-sm">Đang tải…</p>}

      {!loading && comments.length === 0 && (
        <div className="card p-6 text-center text-muted">Chưa có comment</div>
      )}

      <div className="card overflow-hidden">
        {comments.map((c, i) => {
          const author = pick(c, ["accountUsername", "author", "from", "username", "name", "userName"]);
          const text = pick(c, ["content", "text", "message", "body"]);
          const plat = pick(c, ["platform"]);
          const time = pick(c, ["createdTime", "created_time", "createdAt"]);
          const postId = typeof c.__postId === "string" ? c.__postId : "";
          const commentId = pick(c, ["id", "_id", "commentId", "comment_id"]);
          const caption = typeof c.__caption === "string" ? c.__caption : "";
          return (
            <div key={commentId || i} className="px-4 py-3 grid gap-2 border-b border-line last:border-0">
              <div className="flex items-start gap-3">
                <div className="w-9 h-9 rounded-full bg-canvas border border-line shrink-0 flex items-center justify-center text-sm font-semibold text-muted mt-0.5">
                  {initial(author || "?")}
                </div>
                <div className="min-w-0 flex-1 grid gap-1.5">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="font-semibold text-ink text-sm">{author || "Ẩn danh"}</span>
                    {plat && <span className="chip">{plat}</span>}
                    {time && <span className="text-xs text-muted ml-auto">{fmtTime(time)}</span>}
                  </div>
                  <p className="text-sm text-ink whitespace-pre-wrap">{text || "(không có nội dung)"}</p>
                  {caption && (
                    <p className="text-xs text-muted truncate">trên bài: {caption}</p>
                  )}
                </div>
              </div>
              <div className="flex gap-2 flex-wrap pl-12">
                <button
                  className="btn btn-ghost !py-1 !px-3 !text-xs"
                  disabled={!postId || !commentId}
                  onClick={() => onReply(c, postId, commentId)}
                >
                  Reply
                </button>
                <button
                  className="btn btn-ghost !py-1 !px-3 !text-xs"
                  disabled={!postId || !commentId}
                  onClick={() =>
                    act(
                      "/api/inbox/comments/like",
                      { postId, commentId, accountId: resolveAccountId(c) },
                      "Đã like."
                    )
                  }
                >
                  Like
                </button>
                <button
                  className="btn btn-ghost !py-1 !px-3 !text-xs"
                  disabled={!postId || !commentId}
                  onClick={() =>
                    act(
                      "/api/inbox/comments/hide",
                      { postId, commentId, accountId: resolveAccountId(c) },
                      "Đã ẩn."
                    )
                  }
                >
                  Ẩn
                </button>
                <button
                  className="btn btn-ghost !py-1 !px-3 !text-xs"
                  disabled={!postId || !commentId}
                  onClick={() => onPrivate(c, postId, commentId)}
                >
                  DM riêng
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
