import { NextRequest, NextResponse } from "next/server";
import path from "node:path";
import { MEDIA_DIR } from "@/lib/paths";
import { publish, type Platform } from "@/lib/blotato";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 300;

function safe(id: string): string {
  return id.replace(/\//g, "__").replace(/[^a-zA-Z0-9._-]/g, "_");
}

export async function POST(req: NextRequest) {
  try {
    const { id, files, platforms, scheduledTime, caption, threadsCaption } =
      (await req.json()) as {
        id: string;
        files: string[];
        platforms: Platform[];
        scheduledTime?: string;
        caption: string;
        threadsCaption?: string;
      };

    if (!caption?.trim()) {
      return NextResponse.json({ error: "thiếu caption" }, { status: 400 });
    }
    const dir = path.join(MEDIA_DIR, safe(id));
    const mediaPaths = (files || []).map((f) => path.join(dir, path.basename(f)));

    const result = await publish({
      mediaPaths,
      caption,
      threadsCaption,
      platforms,
      scheduledTime: scheduledTime || undefined,
    });
    return NextResponse.json({ result });
  } catch (e) {
    return NextResponse.json({ error: (e as Error).message }, { status: 500 });
  }
}
