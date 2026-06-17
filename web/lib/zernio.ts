import "./env";
import { getKey } from "./keys";

// Zernio public API client. Base + auth verified LIVE.
// Spec: https://docs.zernio.com/api/openapi  (base https://zernio.com/api, paths /v1/...)
const DEFAULT_BASE = "https://zernio.com/api/v1";

function cfg() {
  const key = getKey("ZERNIO_API_KEY").trim();
  const base = (process.env.ZERNIO_API_BASE || DEFAULT_BASE).replace(/\/$/, "");
  return { key, base };
}

export function isConfigured(): boolean {
  return Boolean(cfg().key);
}

type Query = Record<string, string | number | boolean | undefined | null>;

export async function zfetch<T = unknown>(
  method: string,
  path: string,
  opts: { query?: Query; body?: unknown } = {}
): Promise<T> {
  const { key, base } = cfg();
  if (!key) throw new Error("ZERNIO_API_KEY chưa cấu hình (đặt ở root .env)");
  const url = new URL(base + path);
  for (const [k, v] of Object.entries(opts.query || {})) {
    if (v !== undefined && v !== null && v !== "") url.searchParams.set(k, String(v));
  }
  const r = await fetch(url, {
    method,
    headers: {
      Authorization: `Bearer ${key}`,
      "Content-Type": "application/json",
    },
    body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined,
  });
  const text = await r.text();
  let json: unknown = null;
  try {
    json = text ? JSON.parse(text) : null;
  } catch {
    json = { raw: text.slice(0, 500) };
  }
  if (!r.ok) {
    const msg =
      (json as { error?: string; message?: string })?.error ||
      (json as { message?: string })?.message ||
      text.slice(0, 300);
    const e = new Error(`Zernio ${method} ${path} → ${r.status}: ${msg}`);
    (e as Error & { status?: number }).status = r.status;
    throw e;
  }
  return json as T;
}

// ---------- Accounts ----------
export type ZAccount = {
  _id: string;
  platform: string;
  displayName?: string;
  profileId?: { _id: string; name?: string } | string;
  metadata?: Record<string, unknown>;
};

export async function listAccounts(query?: { platform?: string; profileId?: string }) {
  const data = await zfetch<{ accounts: ZAccount[] }>("GET", "/accounts", { query });
  return data.accounts || [];
}

// Lấy profileId mặc định (nhiều create cần profileId).
export async function defaultProfileId(): Promise<string | undefined> {
  const accs = await listAccounts();
  for (const a of accs) {
    const p = typeof a.profileId === "string" ? a.profileId : a.profileId?._id;
    if (p) return p;
  }
  return undefined;
}

export function followerStats(query?: {
  accountIds?: string;
  profileId?: string;
  fromDate?: string;
  toDate?: string;
  granularity?: string;
}) {
  return zfetch("GET", "/accounts/follower-stats", { query });
}

export function accountsHealth() {
  return zfetch("GET", "/accounts/health");
}

// ---------- Analytics ----------
export function getAnalytics(query?: {
  postId?: string;
  platform?: string;
  profileId?: string;
  accountId?: string;
  source?: string;
  fromDate?: string;
  toDate?: string;
  limit?: number;
  page?: number;
  sortBy?: string;
  order?: string;
}) {
  return zfetch("GET", "/analytics", { query });
}

// ---------- Published posts (cho post picker) ----------
// Nguồn: /analytics trả posts[] đã publish, mỗi post có content (caption),
// mediaType, thumbnailUrl, và platforms[].platformPostId (ID native để scope rule).
export type PickerPost = {
  platformPostId: string;
  zid: string;
  accountId: string;
  platform: string;
  caption: string;
  mediaType: string;
  thumbnail: string | null;
  url: string | null;
  publishedAt: string | null;
};

type AnalyticsPost = {
  _id?: string;
  content?: string;
  mediaType?: string;
  thumbnailUrl?: string;
  platformPostUrl?: string;
  publishedAt?: string;
  platform?: string;
  accountId?: string;
  platformPostId?: string;
  platforms?: Array<{
    platformPostId?: string;
    accountId?: string;
    platform?: string;
    platformPostUrl?: string;
  }>;
};

export async function listPublishedPosts(query?: {
  accountId?: string;
  limit?: number;
}): Promise<PickerPost[]> {
  const data = (await getAnalytics({
    accountId: query?.accountId,
    limit: query?.limit ?? 50,
  })) as { posts?: AnalyticsPost[] };
  const out: PickerPost[] = [];
  for (const p of data.posts || []) {
    const platforms =
      Array.isArray(p.platforms) && p.platforms.length
        ? p.platforms
        : [{ platformPostId: p.platformPostId, accountId: p.accountId, platform: p.platform }];
    for (const pl of platforms) {
      if (!pl.platformPostId) continue;
      if (query?.accountId && pl.accountId && pl.accountId !== query.accountId) continue;
      out.push({
        platformPostId: String(pl.platformPostId),
        zid: String(p._id || ""),
        accountId: String(pl.accountId || p.accountId || ""),
        platform: String(pl.platform || p.platform || ""),
        caption: String(p.content || "").trim(),
        mediaType: String(p.mediaType || ""),
        thumbnail: p.thumbnailUrl || null,
        url: pl.platformPostUrl || p.platformPostUrl || null,
        publishedAt: p.publishedAt || null,
      });
    }
  }
  return out;
}

// ---------- Inbox: comments ----------
export function listComments(query?: {
  platform?: string;
  accountId?: string;
  profileId?: string;
  since?: string;
  minComments?: number;
  limit?: number;
  cursor?: string;
}) {
  return zfetch("GET", "/inbox/comments", { query });
}

export function listCommentsOnPost(postId: string, accountId?: string) {
  return zfetch("GET", `/inbox/comments/${encodeURIComponent(postId)}`, {
    query: { accountId },
  });
}

// Reply công khai vào 1 comment (commentId) hoặc post.
export function replyComment(
  postId: string,
  body: { accountId: string; message: string; commentId?: string }
) {
  return zfetch("POST", `/inbox/comments/${encodeURIComponent(postId)}`, { body });
}

// Gửi DM riêng cho người comment (IG/FB, trong 7 ngày).
export function privateReply(
  postId: string,
  commentId: string,
  body: { accountId: string; message: string }
) {
  return zfetch(
    "POST",
    `/inbox/comments/${encodeURIComponent(postId)}/${encodeURIComponent(commentId)}/private-reply`,
    { body }
  );
}

export function likeComment(postId: string, commentId: string, accountId: string) {
  return zfetch(
    "POST",
    `/inbox/comments/${encodeURIComponent(postId)}/${encodeURIComponent(commentId)}/like`,
    { body: { accountId } }
  );
}

export function hideComment(postId: string, commentId: string, accountId: string) {
  return zfetch(
    "POST",
    `/inbox/comments/${encodeURIComponent(postId)}/${encodeURIComponent(commentId)}/hide`,
    { body: { accountId } }
  );
}

// ---------- Inbox: conversations (DM) ----------
export function listConversations(query?: { platform?: string; accountId?: string }) {
  return zfetch("GET", "/inbox/conversations", { query });
}

export function listMessages(conversationId: string, accountId?: string) {
  return zfetch(
    "GET",
    `/inbox/conversations/${encodeURIComponent(conversationId)}/messages`,
    { query: { accountId } }
  );
}

export function sendMessage(
  conversationId: string,
  body: { accountId: string; message: string }
) {
  return zfetch(
    "POST",
    `/inbox/conversations/${encodeURIComponent(conversationId)}/messages`,
    { body }
  );
}

// ---------- Inbox: reviews ----------
export function listReviews(query?: { platform?: string; accountId?: string }) {
  return zfetch("GET", "/inbox/reviews", { query });
}

export function replyReview(reviewId: string, body: { accountId: string; message: string }) {
  return zfetch("POST", `/inbox/reviews/${encodeURIComponent(reviewId)}/reply`, { body });
}

// ---------- Contacts ----------
export function listContacts(query?: {
  profileId?: string;
  search?: string;
  tag?: string;
  platform?: string;
  limit?: number;
  skip?: number;
}) {
  return zfetch("GET", "/contacts", { query });
}

export function createContact(body: {
  profileId: string;
  name: string;
  email?: string;
  tags?: string[];
  notes?: string;
}) {
  return zfetch("POST", "/contacts", { body });
}

// ---------- Campaigns: broadcasts ----------
export function listBroadcasts(query?: { profileId?: string; limit?: number; page?: number }) {
  return zfetch("GET", "/broadcasts", { query });
}
export function createBroadcast(body: {
  profileId: string;
  accountId: string;
  platform: string;
  name: string;
  description?: string;
  message?: unknown;
}) {
  return zfetch("POST", "/broadcasts", { body });
}
export function addBroadcastRecipients(
  broadcastId: string,
  body: { contactIds?: string[]; phones?: string[]; useSegment?: boolean }
) {
  return zfetch("POST", `/broadcasts/${encodeURIComponent(broadcastId)}/recipients`, { body });
}
export function sendBroadcast(broadcastId: string) {
  return zfetch("POST", `/broadcasts/${encodeURIComponent(broadcastId)}/send`, { body: {} });
}
export function scheduleBroadcast(broadcastId: string, scheduledAt: string) {
  return zfetch("POST", `/broadcasts/${encodeURIComponent(broadcastId)}/schedule`, {
    body: { scheduledAt },
  });
}

// ---------- Campaigns: sequences ----------
export function listSequences(query?: { profileId?: string; limit?: number; page?: number }) {
  return zfetch("GET", "/sequences", { query });
}
export function createSequence(body: {
  profileId: string;
  accountId: string;
  platform: string;
  name: string;
  steps: unknown[];
}) {
  return zfetch("POST", "/sequences", { body });
}
export function activateSequence(id: string) {
  return zfetch("POST", `/sequences/${encodeURIComponent(id)}/activate`, { body: {} });
}
export function pauseSequence(id: string) {
  return zfetch("POST", `/sequences/${encodeURIComponent(id)}/pause`, { body: {} });
}
export function enrollSequence(id: string, contactIds: string[]) {
  return zfetch("POST", `/sequences/${encodeURIComponent(id)}/enroll`, { body: { contactIds } });
}

// ---------- Comment-to-DM automations (keyword-gated) ----------
export function listAutomations(query?: { profileId?: string; accountId?: string }) {
  return zfetch("GET", "/comment-automations", { query });
}
export function createAutomation(body: {
  profileId: string;
  accountId: string;
  name: string;
  dmMessage: string;
  keywords?: string[];
  matchMode?: "exact" | "contains";
  platformPostId?: string;
  postId?: string;
  commentReply?: string;
}) {
  return zfetch("POST", "/comment-automations", { body });
}
export function updateAutomation(
  id: string,
  body: Partial<{
    name: string;
    keywords: string[];
    matchMode: string;
    dmMessage: string;
    commentReply: string;
    isActive: boolean;
  }>
) {
  return zfetch("PATCH", `/comment-automations/${encodeURIComponent(id)}`, { body });
}
export function deleteAutomation(id: string) {
  return zfetch("DELETE", `/comment-automations/${encodeURIComponent(id)}`);
}
export function automationLogs(id: string) {
  return zfetch("GET", `/comment-automations/${encodeURIComponent(id)}/logs`);
}
