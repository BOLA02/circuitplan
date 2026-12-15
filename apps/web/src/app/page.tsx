import Image from "next/image";
import { useState, useEffect } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

type HealthStatus = "idle" | "loading" | "success" | "failure";

interface HealthData {
  status: string;
  service: string;
  version: string;
  environment: string;
}

interface HealthState {
  status: HealthStatus;
  data: HealthData | null;
  error: string | null;
}

export default function Home() {
  const [health, setHealth] = useState<HealthState>({
    status: "idle",
    data: null,
    error: null,
  });

  const fetchHealth = async (): Promise<void> => {
    setHealth({ status: "loading", data: null, error: null });
    try {
      const response = await fetch(`${API_URL}/health`, {
        headers: { Accept: "application/json" },
      });
      if (!response.ok) {
        throw new Error(`Health check failed: ${response.status}`);
      }
      const data: HealthData = await response.json();
      setHealth({ status: "success", data, error: null });
    } catch (err) {
      setHealth({
        status: "failure",
        data: null,
        error: err instanceof Error ? err.message : "Unknown error",
      });
    }
  };

  useEffect(() => {
    fetchHealth();
  }, []);

  return (
    <div className="flex flex-col flex-1 items-center justify-center bg-zinc-50 font-sans dark:bg-black">
      <main className="flex flex-1 w-full max-w-3xl flex-col items-center justify-between py-32 px-16 bg-white dark:bg-black sm:items-start">
        <Image
          className="dark:invert h-5 w-[100px]"
          src="/next.svg"
          alt="Next.js logo"
          width={100}
          height={20}
          priority
        />
        <div className="flex flex-col items-center gap-6 text-center sm:items-start sm:text-left">
          <h1 className="max-w-xs text-3xl font-semibold leading-10 tracking-tight text-black dark:text-zinc-50">
            CircuitPlan API Status
          </h1>
          <button
            onClick={fetchHealth}
            className="flex h-12 w-full items-center justify-center gap-2 rounded-full bg-foreground px-5 text-background transition-colors hover:bg-[#383838] dark:hover:bg-[#ccc] md:w-[158px]"
          >
            Check API Health
          </button>
          {health.status === "loading" && (
            <p className="text-zinc-600 dark:text-zinc-400">Connecting to API...</p>
          )}
          {health.status === "success" && health.data && (
            <div className="flex flex-col items-start gap-2 text-zinc-600 dark:text-zinc-400">
              <p>
                <span className="font-semibold">Service:</span>{" "}
                {health.data.service}
              </p>
              <p>
                <span className="font-semibold">Status:</span>{" "}
                {health.data.status}
              </p>
              <p>
                <span className="font-semibold">Version:</span>{" "}
                {health.data.version}
              </p>
              <p>
                <span className="font-semibold">Environment:</span>{" "}
                {health.data.environment}
              </p>
            </div>
          )}
          {health.status === "failure" && (
            <p className="text-red-600 dark:text-red-400 font-medium">
              Unable to reach API: {health.error}
            </p>
          )}
        </div>
      </main>
    </div>
  );
}
