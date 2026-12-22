import type { IconType } from "react-icons";
import { FiBookOpen, FiFeather, FiSun, FiUser, FiZap } from "react-icons/fi";
import type { Group, WorkflowId } from "@/lib/model";

/** The glyph of each stream of videos. Its hue comes from the `stream-<id>` class (globals.css). */
export const STREAM_ICON: Record<WorkflowId, IconType> = { nlm: FiBookOpen, fact: FiZap, story: FiFeather, mythology: FiSun, stickman: FiUser };

/** The hue of an upload group as a CSS colour, for a line: an edge takes a stroke, not a class. */
export const streamColor = (group: Group) => `var(--stream-${group})`;
