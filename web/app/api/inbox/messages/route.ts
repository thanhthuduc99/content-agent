import { NextRequest, NextResponse } from "next/server";
import { listMessages, sendMessage } from "@/lib/zernio";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  try {
    const q = req.nextUrl.searchParams;
    const conversationId = q.get("conversationId") || undefined;
    const accountId = q.get("accountId") || undefined;
    if (!conversationId) {
      return NextResponse.json({ error: "thiếu conversationId" }, { status: 400 });
    }
    const data = await listMessages(conversationId, accountId);
    return NextResponse.json({ data });
  } catch (e) {
    return NextResponse.json({ error: (e as Error).message }, { status: 502 });
  }
}

export async function POST(req: NextRequest) {
  try {
    const { conversationId, accountId, message } = (await req.json()) as {
      conversationId: string;
      accountId: string;
      message: string;
    };
    if (!conversationId || !accountId || !message?.trim()) {
      return NextResponse.json(
        { error: "thiếu conversationId/accountId/message" },
        { status: 400 }
      );
    }
    const data = await sendMessage(conversationId, { accountId, message });
    return NextResponse.json({ data });
  } catch (e) {
    return NextResponse.json({ error: (e as Error).message }, { status: 502 });
  }
}
