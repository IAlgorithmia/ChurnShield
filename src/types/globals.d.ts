declare const process: {
  env: Record<string, string | undefined>;
  stdout: {
    write: (chunk: string) => void;
  };
  stderr: {
    write: (chunk: string) => void;
  };
};
