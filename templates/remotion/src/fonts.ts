import { continueRender, delayRender } from "remotion";
import "@fontsource/ibm-plex-sans/latin-400.css";
import "@fontsource/ibm-plex-sans/latin-500.css";
import "@fontsource/ibm-plex-sans/latin-600.css";

// IBM Plex Sans (SIL OFL) from node_modules: renders never wait on the network.
export const fontFamily = "'IBM Plex Sans', system-ui, sans-serif";
const handle = delayRender("Loading IBM Plex Sans");
Promise.all([400, 500, 600].map((w) => document.fonts.load(`${w} 40px 'IBM Plex Sans'`)))
  .then(() => document.fonts.ready)
  .then(() => continueRender(handle));
