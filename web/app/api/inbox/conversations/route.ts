import { NextRequest, NextResponse } from "next/server";
import { listConversations } from "@/lib/zernio";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  try {
    const q = req.nextUrl.searchParams;
    const platform = q.get("platform") || undefined;
    const accountId = q.get("accountId") || undefined;
    const data = await listConversations({ platform, accountId });
    return NextResponse.json({ data });
  } catch (e) {
    return NextResponse.json({ error: (e as Error).message }, { status: 502 });
  }
}
