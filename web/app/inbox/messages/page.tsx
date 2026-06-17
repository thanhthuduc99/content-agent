"use client";
import { useCallback, useEffect, useState } from "react";
import Link from "next/link";

type Account = { id: string; platform: string; name: string };
type AnyObj = Record<string, unknown>;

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
          className={`chip ${active === t.href ? "border-brand text-brand bg-surface" : ""}`}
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

function findArray(data: unknown): AnyObj[] {
  if (!data) return [];
  if (Array.isArray(data)) return data as AnyObj[];
  const d = data as AnyObj;
  for (const key of ["conversations", "messages", "data", "items", "results"]) {
    const v = d[key];
    if (Array.isArray(v)) return v as AnyObj[];
    if (v && typeof v === "object") {
      const nested = findArray(v);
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

// Short relative-ish label for the conversation list (5m, 25m, May 18…)
function fmtShort(v: string): string {
  const d = new Date(v);
  if (isNaN(d.getTime())) return v;
  const diff = Date.now() - d.getTime();
  const min = Math.floor(diff / 60000);
  if (min < 1) return "vừa xong";
  if (min < 60) return `${min}m`;
  const hr = Math.floor(min / 60);
  if (hr < 24) return `${hr}h`;
  return d.toLocaleDateString("vi-VN", { day: "2-digit", month: "short" });
}

function initial(s: string): string {
  const t = s.trim();
  return t ? t[0].toUpperCase() : "?";
}

export default function MessagesPage() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [platform, setPlatform] = useState("");
  const [accountId, setAccountId] = useState("");
  const [convRaw, setConvRaw] = useState<unknown>(null);
  const [loadingConv, setLoadingConv] = useState(false);
  const [err, setErr] = useState("");

  const [activeConv, setActiveConv] = useState("");
  const [activeWho, setActiveWho] = useState("");
  const [msgRaw, setMsgRaw] = useState<unknown>(null);
  const [loadingMsg, setLoadingMsg] = useState(false);
  const [draft, setDraft] = useState("");
  const [sendMsg, setSendMsg] = useState("");

  useEffect(() => {
    fetch("/api/accounts")
      .then((r) => r.json())
      .then((d) => setAccounts(d.accounts || []))
      .catch(() => {});
  }, []);

  const loadConversations = useCallback(async () => {
    setLoadingConv(true);
    setErr("");
    try {
      const qs = new URLSearchParams();
      if (platform) qs.set("platform", platform);
      if (accountId) qs.set("accountId", accountId);
      const r = await fetch(`/api/inbox/conversations?${qs.toString()}`);
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || "Không tải được hội thoại");
      setConvRaw(d.data);
    } catch (e) {
      setErr((e as Error).message);
      setConvRaw(null);
    } finally {
      setLoadingConv(false);
    }
  }, [platform, accountId]);

  // Tự tải lại khi đổi nền tảng / tài khoản.
  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  async function openConversation(convId: string, who: string) {
    setActiveConv(convId);
    setActiveWho(who);
    setMsgRaw(null);
    setSendMsg("");
    setLoadingMsg(true);
    try {
      const qs = new URLSearchParams({ conversationId: convId });
      if (accountId) qs.set("accountId", accountId);
      const r = await fetch(`/api/inbox/messages?${qs.toString()}`);
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || "Không tải được tin nhắn");
      setMsgRaw(d.data);
    } catch (e) {
      setSendMsg((e as Error).message);
    } finally {
      setLoadingMsg(false);
    }
  }

  async function send() {
    if (!draft.trim() || !activeConv) return;
    const acc = accountId || accounts[0]?.id || prompt("accountId để gửi?") || "";
    if (!acc) return;
    setSendMsg("");
    try {
      const r = await fetch("/api/inbox/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ conversationId: activeConv, accountId: acc, message: draft }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || "Gửi lỗi");
      setDraft("");
      setSendMsg("Đã gửi.");
      openConversation(activeConv, activeWho);
    } catch (e) {
      setSendMsg((e as Error).message);
    }
  }

  const conversations = findArray(convRaw);
  const messages = findArray(msgRaw);
  const platforms = Array.from(new Set(accounts.map((a) => a.platform)));

  return (
    <div className="grid gap-4">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-bold text-ink">Tin nhắn</h1>
          <p className="text-sm text-muted mt-0.5">Hộp thư hợp nhất từ các kênh đã kết nối.</p>
        </div>
        <InboxNav active="/inbox/messages" />
      </div>

      {/* Pill filters */}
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
        <button className="btn btn-primary !py-1.5 !text-xs" onClick={loadConversations} disabled={loadingConv}>
          {loadingConv ? "Đang tải…" : "Tải lại"}
        </button>
      </div>

      {err && <p className="text-brand text-sm">{err}</p>}

      <div className="grid md:grid-cols-[360px_1fr] gap-4 items-start">
        {/* Conversation list */}
        <div className="card overflow-hidden">
          <div className="flex items-center justify-between px-4 py-3 border-b border-line">
            <span className="text-sm font-semibold text-ink">Hội thoại</span>
            <span className="text-xs text-muted">{conversations.length} mục</span>
          </div>
          <div className="max-h-[68vh] overflow-auto">
            {loadingConv && <p className="text-muted text-sm p-4">Đang tải…</p>}
            {!loadingConv && conversations.length === 0 && (
              <p className="text-muted text-sm p-4">Chưa có hội thoại</p>
            )}
            {conversations.map((c, i) => {
              const id = pick(c, ["id", "_id", "conversationId"]);
              const who = pick(c, ["participantName", "name", "participant", "from", "username", "title"]);
              const plat = pick(c, ["platform"]);
              const acc = pick(c, ["accountUsername", "accountName", "account"]);
              const pic = pick(c, ["participantPicture", "picture", "avatar"]);
              const last = pick(c, ["lastMessage", "snippet", "preview"]);
              const time = pick(c, ["updatedTime", "lastMessageTime", "createdTime", "createdAt"]);
              const unread = c.unread === true || c.isUnread === true || Number(c.unreadCount) > 0;
              const isActive = activeConv === id;
              return (
                <button
                  key={id || i}
                  onClick={() => openConversation(id, who)}
                  className={`w-full text-left px-4 py-3 flex items-start gap-3 border-b border-line last:border-0 transition-colors ${
                    isActive ? "bg-canvas" : "hover:bg-canvas"
                  }`}
                >
                  {pic ? (
                    // eslint-disable-next-line @next/next/no-img-element
                    <img src={pic} alt="" className="w-10 h-10 rounded-full object-cover shrink-0" />
                  ) : (
                    <div className="w-10 h-10 rounded-full bg-canvas border border-line shrink-0 flex items-center justify-center text-sm font-semibold text-muted">
                      {initial(who || id || "?")}
                    </div>
                  )}
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-1.5">
                      <span className="font-semibold text-ink text-sm truncate">
                        {who || id || "Hội thoại"}
                      </span>
                      {acc && <span className="text-xs text-muted truncate">· via @{acc}</span>}
                      {time && <span className="text-xs text-muted ml-auto shrink-0">{fmtShort(time)}</span>}
                    </div>
                    <div className="flex items-center gap-2 mt-0.5">
                      <span className="text-xs text-muted truncate flex-1">{last || plat || "(trống)"}</span>
                      {unread && <span className="w-2 h-2 rounded-full bg-brand shrink-0" />}
                    </div>
                  </div>
                </button>
              );
            })}
          </div>
        </div>

        {/* Chat pane */}
        <div className="card flex flex-col min-h-[68vh] max-h-[68vh]">
          {!activeConv && (
            <div className="flex-1 flex flex-col items-center justify-center text-center gap-1 p-8">
              <div className="text-base font-semibold text-ink">Chọn một hội thoại</div>
              <p className="text-sm text-muted">Chọn một hội thoại bên trái để xem tin nhắn.</p>
            </div>
          )}
          {activeConv && (
            <>
              <div className="flex items-center gap-3 px-4 py-3 border-b border-line shrink-0">
                <div className="w-9 h-9 rounded-full bg-canvas border border-line flex items-center justify-center text-sm font-semibold text-muted">
                  {initial(activeWho || "?")}
                </div>
                <span className="font-semibold text-ink text-sm truncate">{activeWho || "Hội thoại"}</span>
              </div>
              <div className="flex-1 grid gap-2 overflow-auto p-4">
                {loadingMsg && <p className="text-muted text-sm">Đang tải…</p>}
                {!loadingMsg && messages.length === 0 && (
                  <p className="text-muted text-sm">Chưa có tin nhắn</p>
                )}
                {messages.map((m, i) => {
                  const text = pick(m, ["text", "content", "message", "body"]);
                  const dir = pick(m, ["direction"]).toLowerCase();
                  const mine =
                    m.fromMe === true ||
                    dir === "out" ||
                    dir === "outbound" ||
                    dir === "sent";
                  const time = pick(m, ["createdTime", "created_time", "createdAt"]);
                  return (
                    <div
                      key={pick(m, ["id", "_id"]) || i}
                      className={`flex ${mine ? "justify-end" : "justify-start"}`}
                    >
                      <div
                        className={`max-w-[80%] rounded-2xl px-3 py-2 text-sm whitespace-pre-wrap ${
                          mine
                            ? "bg-brand text-white rounded-br-sm"
                            : "bg-canvas text-ink border border-line rounded-bl-sm"
                        }`}
                      >
                        <div>{text || "(trống)"}</div>
                        {time && (
                          <div
                            className={`text-[10px] mt-1 ${mine ? "text-white/70" : "text-muted"}`}
                          >
                            {fmtTime(time)}
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
              <div className="border-t border-line p-3 shrink-0 grid gap-2">
                <textarea
                  className="textarea"
                  rows={2}
                  placeholder="Nhập tin nhắn…"
                  value={draft}
                  onChange={(e) => setDraft(e.target.value)}
                />
                <div className="flex items-center gap-3">
                  <button className="btn btn-primary" disabled={!draft.trim()} onClick={send}>
                    Gửi
                  </button>
                  {sendMsg && <span className="text-sm text-muted">{sendMsg}</span>}
                </div>
              </div>
            </>
          )}
        </div>
      </div>

      <details className="card p-4">
        <summary className="cursor-pointer text-sm font-semibold text-muted">
          Dữ liệu thô (JSON)
        </summary>
        <pre className="text-xs bg-canvas border border-line rounded-lg p-3 overflow-auto max-h-96 mt-3">
          {JSON.stringify({ conversations: convRaw, messages: msgRaw }, null, 2)}
        </pre>
      </details>
    </div>
  );
}
