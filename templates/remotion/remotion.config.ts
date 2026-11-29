import { Config } from "@remotion/cli/config";

// Optional: render with an installed Chrome or Edge instead of downloading Remotion's own browser.
//   PowerShell: $env:REMOTION_BROWSER = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
if (process.env.REMOTION_BROWSER) Config.setBrowserExecutable(process.env.REMOTION_BROWSER);
Config.setConcurrency(Number(process.env.REMOTION_CONCURRENCY ?? 4));
