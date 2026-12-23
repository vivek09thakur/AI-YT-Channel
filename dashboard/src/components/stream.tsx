import type { IconType } from "react-icons";
import { FiBookOpen, FiFeather, FiSun, FiUser, FiZap } from "react-icons/fi";
import type { Group, WorkflowId } from "@/lib/model";

/** The glyph of each stream of videos. Its hue comes from the `stream-<id>` class (globals.css). */
export const STREAM_ICON: Record<WorkflowId, IconType> = { nlm: FiBookOpen, fact: FiZap, story: FiFeather, mythology: FiSun, stickman: FiUser };

/** The hue of a stream as a CSS colour, by its workflow or its upload group, for a line or a chart mark: those take a colour, not a class. */
export const streamColor = (stream: Group | WorkflowId) => `var(--stream-${stream})`;
