import { NextRequest, NextResponse } from "next/server";
import { replyComment } from "@/lib/zernio";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(req: NextRequest) {
  try {
    const { postId, commentId, accountId, message } = (await req.json()) as {
      postId: string;
      commentId?: string;
      accountId: string;
      message: string;
    };
    if (!postId || !accountId || !message?.trim()) {
      return NextResponse.json({ error: "thiếu postId/accountId/message" }, { status: 400 });
    }
    const data = await replyComment(postId, { accountId, message, commentId });
    return NextResponse.json({ data });
  } catch (e) {
    return NextResponse.json({ error: (e as Error).message }, { status: 502 });
  }
}
