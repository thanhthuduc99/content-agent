import { NextRequest, NextResponse } from "next/server";
import { privateReply } from "@/lib/zernio";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(req: NextRequest) {
  try {
    const { postId, commentId, accountId, message } = (await req.json()) as {
      postId: string;
      commentId: string;
      accountId: string;
      message: string;
    };
    if (!postId || !commentId || !accountId || !message?.trim()) {
      return NextResponse.json(
        { error: "thiếu postId/commentId/accountId/message" },
        { status: 400 }
      );
    }
    const data = await privateReply(postId, commentId, { accountId, message });
    return NextResponse.json({ data });
  } catch (e) {
    return NextResponse.json({ error: (e as Error).message }, { status: 502 });
  }
}
