import type { Citation } from "@/api/chat";
import type { Meeting } from "@/api/meetings";
import type { TranscriptResponse } from "@/api/transcript";

/** A question no meeting covers — used to exercise the "not discussed" guardrail. */
export const OFF_TOPIC_QUESTION = "What is the company's vacation policy?";

const teamStandup: Meeting = {
  id: "team-standup",
  title: "team standup",
  date: "2026-07-15",
  filename: "team-standup.txt",
  participants: ["Priya", "Dev", "Marco", "Sofia"],
  duration_seconds: 105,
  chunk_count: 1,
  created_at: "2026-07-15T15:03:32.538847Z",
  insights: {
    decisions: [
      "The analytics dashboard is being pushed to the next sprint to focus on checkout.",
      "A mid-sprint demo will be held on Wednesday afternoon.",
    ],
    action_items: [
      { task: "Wire up new error states for the checkout refactor", owner: "Dev", due: null },
      { task: "Send updated Stripe test keys to Dev", owner: "Marco", due: "End of day" },
    ],
    key_topics: ["Checkout refactor progress", "Mid-sprint demo planning"],
  },
};

const incidentRetro: Meeting = {
  id: "incident-retro",
  title: "incident retro",
  date: "2026-07-15",
  filename: "incident-retro.txt",
  participants: ["Lena", "Raj", "Tom"],
  duration_seconds: 128,
  chunk_count: 1,
  created_at: "2026-07-15T15:04:10.000000Z",
  insights: {
    decisions: ["Config changes to production now require a second reviewer."],
    action_items: [
      { task: "Update the deploy pipeline to enforce two approvals", owner: "Tom", due: null },
    ],
    key_topics: ["Slow alerting", "Unguarded config changes"],
  },
};

/** Fixture meeting list; order matters — the Insights page defaults to MEETINGS[0]. */
export const MEETINGS: Meeting[] = [teamStandup, incidentRetro];

/** Full transcripts keyed by meeting id, served for the citation side panel. */
export const TRANSCRIPTS: Record<string, TranscriptResponse> = {
  "incident-retro": {
    meeting_id: "incident-retro",
    turns: [
      { speaker: "Lena", timestamp: "00:00:02", seconds: 2, text: "Welcome to the retro for yesterday's API outage." },
      { speaker: "Lena", timestamp: "00:01:10", seconds: 70, text: "First decision: config changes to production now require a second reviewer." },
      { speaker: "Tom", timestamp: "00:01:22", seconds: 82, text: "Agreed. I'll update the deploy pipeline to enforce two approvals on prod config changes." },
      { speaker: "Raj", timestamp: "00:01:41", seconds: 101, text: "Yes, I'll add a crash-loop alert with no averaging window by end of week." },
    ],
  },
};

const citations: Citation[] = [
  {
    meeting_id: "incident-retro",
    meeting_title: "incident retro",
    timestamp: "00:01:22",
    snippet: "I'll update the deploy pipeline to enforce two approvals on prod config changes.",
    chunk_id: "incident-retro-0",
  },
  {
    meeting_id: "incident-retro",
    meeting_title: "incident retro",
    timestamp: "00:01:41",
    snippet: "I'll add a crash-loop alert with no averaging window by end of week.",
    chunk_id: "incident-retro-0",
  },
];

type ChatResponseShape = { answer: string; citations: Citation[] };

/** Grounded answer returned for an on-topic question. */
export const CHAT_ANSWER: ChatResponseShape = {
  answer:
    "Two action items came out of the incident retro: Tom will enforce two approvals on prod config changes [incident retro @ 00:01:22], and Raj will add a crash-loop alert [incident retro @ 00:01:41].",
  citations,
};

/** Guardrail answer returned for an off-topic question — no citations. */
export const CHAT_NOT_DISCUSSED: ChatResponseShape = {
  answer: "That topic was not discussed in any of the provided meeting transcripts.",
  citations: [],
};
