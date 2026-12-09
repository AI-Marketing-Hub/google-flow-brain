# Current requirements

Verified against primary pages on 2026-12-09. Refresh due 2026-12-16, and recheck account settings before every generation.

The canonical structured profile is capabilities.json. Flow help lists two video models, Omni Flash 1.2 and Veo 3.1 Lite. Veo Extend was scheduled to retire on 2026-11-05, and Veo 3.1 Fast, Quality, and Omni Flash 1.1 on 2026-12-05. Those dates come from the 2026-11-13 captures. The pages read on 2026-12-09 no longer mention those models. [Models](https://support.google.com/flow/answer/16352836?hl=en)

Image models: Nano Banana 3 was announced for Flow on 2026-12-08 and is rolling out on web and mobile. Help lists it beside Nano Banana 2.1, Nano Banana 2 Lite, and Nano Banana Pro. Nano Banana Pro is limited to Ultra subscribers and retires on 2026-12-22. Nano Banana 3 generates natively at 1K or 2K and accepts up to 14 reference images. [Announcement](https://blog.google/innovation-and-ai/models-and-research/google-labs/google-flow-nano-banana-3/)

Image generations and upscales currently cost 0 credits. Daily limits apply per model and plan: Nano Banana 3 at 1K allows 20, 150, or 600 per day for no plan, Plus and Pro, or Ultra. Native 2K needs a subscription. 4K upscale is Ultra only. 8K upscale is Ultra only, web only, and starts from a native 2K Nano Banana 3 image. Uploaded images cannot be upscaled. The full table is in capabilities.json. [Images](https://support.google.com/flow/answer/16729550?hl=en)

Image editing: help documents object selection with Edit, Extract, Color, and Remove actions, and up to five queued object edits applied in one generation turn. Extract and Remove background run only on Nano Banana 3, run immediately, and count against its daily limit whatever model the prompt box shows. The announcement says the image editor and the new Flow Tools are web only. Help names two of the eight announced tools, Image Extract and SVG Editor, both subscriber only with daily call limits.

CONTESTED: the creation page still says Flow sets the image model to Nano Banana Pro by default, while the models page limits that model to Ultra and schedules its retirement. Read the active model in the prompt box before every image generation.

For Omni 1.2, current Flow help distinguishes free and subscriber length limits, extension eligibility, and 360p versus 720p. Veo Lite has mode-specific lengths and no video editing or extension. The local planner intentionally covers these two forward-path models. It does not claim every possible Flow operation is modeled.

Displayed account settings and quote must be checked after adding references or choosing a feature because compatibility routing may change the active model. Costs are per output, and some requests produce multiple outputs. [Credits](https://support.google.com/flow/answer/16526234?hl=en)

Omni upscales are now in the credit table: 720p or 1080p costs 0 credits through 10 seconds for subscribers, and 4K is Ultra only at 50 credits through 10 seconds. The local estimator still excludes upscales.

CONTESTED: the DeepMind Omni prompting guide contains an older extension description. Current Flow help specifies Omni 1.2 subscribers. Use the help page for Flow execution limits and the model guide for craft. [Editing](https://support.google.com/flow/answer/16935718?hl=en)

Surface separation: the current Gemini API video page reports a 2026-10-22 shutdown for Veo 3.1 Preview API IDs and directs users to Omni 1.2 or the separately documented enterprise platform. That is an API migration, not proof that Flow removed Veo Lite. [API guide](https://aistudio.google.com/docs/video)

The capability registry owns dated official-documentation facts. A separate private production inspected one account and generated three video candidates; it does not establish every region, account, or operation. Current observed UI coverage and remaining limits are in [Operator Verification Coverage](../wiki/concepts/Operator%20Verification%20Coverage.md). Per-project quotes and billing remain private.

Refresh limits on 2026-12-09: 20 official pages were read again without an account session and 33 pinned repository files matched their retained hashes. Both kodelyx repositories returned not found, so their 13 records keep their old dates. The signed-in interface, the control inventory, and both Tools galleries were captured again read-only the same day in one Ultra account. That confirmed the Nano Banana 3 menu entry, the eight Nano Banana 3 tools, and the image editor object menu. No edit, tool, upscale, or generation was run.
