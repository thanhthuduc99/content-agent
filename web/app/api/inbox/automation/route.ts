import { NextRequest, NextResponse } from "next/server";
import { createAutomation, defaultProfileId } from "@/lib/zernio";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(req: NextRequest) {
  try {
    const body = (await req.json()) as {
      profileId?: string;
      accountId: string;
      name: string;
      keywords: string[];
      dmMessage: string;
      publicReply?: string;
      matchMode?: "exact" | "contains";
    };
    if (!body.accountId || !body.dmMessage?.trim()) {
      return NextResponse.json({ error: "thiếu accountId/dmMessage" }, { status: 400 });
    }
    const profileId = body.profileId || (await defaultProfileId());
    if (!profileId) {
      return NextResponse.json({ error: "thiếu profileId" }, { status: 400 });
    }
    const data = await createAutomation({
      profileId,
      accountId: body.accountId,
      name: body.name,
      dmMessage: body.dmMessage,
      keywords: body.keywords,
      matchMode: body.matchMode,
      commentReply: body.publicReply,
    });
    return NextResponse.json({ data });
  } catch (e) {
    return NextResponse.json({ error: (e as Error).message }, { status: 502 });
  }
}
