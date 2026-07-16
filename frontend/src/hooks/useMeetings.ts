import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  deleteMeeting,
  listMeetings,
  uploadMeetings,
  type Meeting,
} from "@/api/meetings";

const MEETINGS_KEY = ["meetings"] as const;

/** List all meetings. */
export function useMeetings() {
  return useQuery({ queryKey: MEETINGS_KEY, queryFn: listMeetings });
}

/** Upload one or more transcript files, refreshing the list on success. */
export function useUploadMeetings() {
  const queryClient = useQueryClient();
  return useMutation<Meeting[], Error, File[]>({
    mutationFn: uploadMeetings,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: MEETINGS_KEY }),
  });
}

/** Delete a meeting, refreshing the list on success. */
export function useDeleteMeeting() {
  const queryClient = useQueryClient();
  return useMutation<void, Error, string>({
    mutationFn: deleteMeeting,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: MEETINGS_KEY }),
  });
}
