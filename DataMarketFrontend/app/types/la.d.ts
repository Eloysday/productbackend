declare const LA: {
  init: (options: { id: string; ck: string; autoTrack?: boolean; hashMode?: boolean }) => void
  track: (event: string, data?: Record<string, any>) => void
}
