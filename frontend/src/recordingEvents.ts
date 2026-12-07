type RecordedModeState = {
  elapsed_seconds: number;
  mode: string;
};

export type ModeTransition = {
  elapsedSeconds: number;
  previousMode: string;
  nextMode: string;
};

export function findModeTransitions(
  states: readonly RecordedModeState[],
): ModeTransition[] {
  const transitions: ModeTransition[] = [];

  for (let index = 1; index < states.length; index += 1) {
    const previous = states[index - 1]!;
    const current = states[index]!;

    if (current.mode !== previous.mode) {
      transitions.push({
        elapsedSeconds: current.elapsed_seconds,
        previousMode: previous.mode,
        nextMode: current.mode,
      });
    }
  }

  return transitions;
}