import { NextRequest, NextResponse } from "next/server";
import { listComments, listCommentsOnPost } from "@/lib/zernio";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  try {
    const q = req.nextUrl.searchParams;
    const platform = q.get("platform") || undefined;
    const accountId = q.get("accountId") || undefined;
    const cursor = q.get("cursor") || undefined;
    const postId = q.get("postId") || undefined;
    // Có postId → trả comment THẬT trên post đó; không → trả danh sách post có comment.
    const data = postId
      ? await listCommentsOnPost(postId, accountId)
      : await listComments({ platform, accountId, cursor });
    return NextResponse.json({ data });
  } catch (e) {
    return NextResponse.json({ error: (e as Error).message }, { status: 502 });
  }
}
