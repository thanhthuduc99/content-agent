import { NextRequest, NextResponse } from "next/server";
import { isConfigured, listConversations } from "@/lib/zernio";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  if (!isConfigured()) {
    return NextResponse.json({ configured: false, items: [] });
  }
  try {
    const platform = req.nextUrl.searchParams.get("platform") || undefined;
    const data = await listConversations({ platform });
    return NextResponse.json({ configured: true, data });
  } catch (e) {
    return NextResponse.json({ configured: true, error: (e as Error).message }, { status: 502 });
  }
}
