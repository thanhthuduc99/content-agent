"use client";
import { useState } from "react";
import PostsBrowser from "@/components/posts-browser";
import CreateFlow from "@/components/create/create-flow";

const PLATFORMS = [
  { value: "tiktok", label: "TikTok" },
  { value: "youtube", label: "YouTube Short" },
  { value: "instagram", label: "Instagram 1" },
  { value: "instagram2", label: "Instagram 2" },
];

export default function ShortsTypePage() {
  const [showCreate, setShowCreate] = useState(false);
  const [reloadKey, setReloadKey] = useState(0);

  return (
    <div>
      <PostsBrowser
        fixedType="short"
        title="Shorts"
        subtitle="Video ngắn — TikTok (chính), YouTube Short, Instagram"
        platformOptions={PLATFORMS}
        reloadKey={reloadKey}
        actions={
          <button className="btn btn-primary" onClick={() => setShowCreate(true)}>
            + Tạo Short
          </button>
        }
      />
      <CreateFlow
        open={showCreate}
        initialType="short"
        onClose={() => setShowCreate(false)}
        onCreated={() => setReloadKey((k) => k + 1)}
      />
    </div>
  );
}
