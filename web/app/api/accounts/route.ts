import { NextResponse } from "next/server";
import { listAccounts, defaultProfileId } from "@/lib/zernio";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET() {
  try {
    const accs = await listAccounts();
    const accounts = accs.map((a) => ({
      id: a._id,
      platform: a.platform,
      name: a.displayName || "",
    }));
    const profileId = await defaultProfileId();
    return NextResponse.json({ accounts, profileId });
  } catch (e) {
    return NextResponse.json({ error: (e as Error).message }, { status: 502 });
  }
}
