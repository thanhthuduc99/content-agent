import { config } from "dotenv";
import path from "node:path";

// web/ sits inside the Content Agent repo. All secrets (Zernio, Blotato +
// account IDs, optional YouTube) live in the root .env. Load it once.
const REPO_ROOT = path.resolve(process.cwd(), "..");

let loaded = false;
export function loadEnv() {
  if (loaded) return;
  config({ path: path.join(REPO_ROOT, ".env") });
  loaded = true;
}

loadEnv();
