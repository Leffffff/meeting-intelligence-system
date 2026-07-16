import { useQuery } from "@tanstack/react-query";

import { getHealth } from "@/api/health";

/** Poll backend health so the header can show a live connection indicator. */
export function useHealth() {
  return useQuery({
    queryKey: ["health"],
    queryFn: getHealth,
    refetchInterval: 30_000,
    retry: false,
  });
}
