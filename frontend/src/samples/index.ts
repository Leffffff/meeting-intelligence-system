import incidentRetro from "./incident-retro.txt?raw";
import productPlanning from "./product-planning.txt?raw";
import teamStandup from "./team-standup.txt?raw";

export interface SampleTranscript {
  filename: string;
  content: string;
}

/** Three realistic sample transcripts bundled with the app, in varied formats. */
export const SAMPLE_TRANSCRIPTS: SampleTranscript[] = [
  { filename: "team-standup.txt", content: teamStandup },
  { filename: "product-planning.txt", content: productPlanning },
  { filename: "incident-retro.txt", content: incidentRetro },
];

/** Build File objects from the bundled samples for upload. */
export function sampleFiles(): File[] {
  return SAMPLE_TRANSCRIPTS.map(
    (sample) =>
      new File([sample.content], sample.filename, { type: "text/plain" }),
  );
}
