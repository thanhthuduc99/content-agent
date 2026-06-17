import { NextRequest, NextResponse } from "next/server";
import { hideComment } from "@/lib/zernio";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(req: NextRequest) {
  try {
    const { postId, commentId, accountId } = (await req.json()) as {
      postId: string;
      commentId: string;
      accountId: string;
    };
    if (!postId || !commentId || !accountId) {
      return NextResponse.json({ error: "thiếu postId/commentId/accountId" }, { status: 400 });
    }
    const data = await hideComment(postId, commentId, accountId);
    return NextResponse.json({ data });
  } catch (e) {
    return NextResponse.json({ error: (e as Error).message }, { status: 502 });
  }
}
