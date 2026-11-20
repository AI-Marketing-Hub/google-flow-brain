# Live Flow end-to-end test, 0.3.3

On 2026-11-13, a separately authorized single attempt completed through the canonical guarded helper with a private run-specific runtime configuration. The selected path was Omni 1.2 Flash, Ingredients with one existing image, 16:9, 720p, eight seconds and one output. The observed 24-credit quote matched the account decrease. Exactly one explicit generation was dispatched; no retries or upscales occurred. Approval was consumed. Both private and canonical live gates are disabled after the run.

## What passed

The existing native image attached and its identity was checked. One prompt fill matched its local bytes. During a 97-second post-input observation, history and account balance stayed unchanged. The coherent profile/quote check and guarded submitOnce path passed. One new native result completed. Browser playback controls progressed from the beginning to the eight-second end. Offline reconciliation cleared the pending-result flag while preserving disabled generation and consumed approval.

The native original MP4 was recovered and its complete video and audio decode passed: H264, 1280x720, 24 fps, 192 video frames, eight seconds; stereo AAC at 48 kHz. Exact media identities, account balances, prompt, hashes and review files remain in the private project. No private project identifiers belong in reusable installations.

## Native blob download recovery

The observed Download media menu offered 720p Original size, alongside separate upscale options. Clicking Original emitted a native download whose URL was a temporary blob on the Flow origin. Playwriter download.saveAs failed because its temporary artifact path was unavailable. A later fetch of the revoked blob URL also failed. No original CDN media response was observed. The existing CDN-only downloadOriginal helper therefore did not pass this case.

The successful read-only recovery retained the exact Blob object before revocation:

1. Verify the selected editor result and the Original size option. Register the native download event before clicking. Do not use an upscale or generate again.
2. Temporarily wrap URL.createObjectURL, call the original unchanged, and retain only the returned URL and Blob in memory. Preserve the original function for cleanup.
3. Click the native 720p Original option once. Match the retained object URL exactly to that download event's URL. An unrelated Blob is not identity evidence.
4. Restore URL.createObjectURL in cleanup. Read the matched Blob with FileReader, transfer its bytes to the local sandbox, check its MP4 signature and write a new private output with exclusive creation. Remove the temporary browser property. Keep the URL and bytes out of logs.
5. Hash the file and run complete audio/video decoding. Record the selected editor identity, native event lineage, suggested filename, byte length and SHA256. A generated result's editor UUID is distinct from a CDN media UUID.

This recipe was exercised successfully for one actual download. It is a retained manual browser recovery, not a new tested library method. A temporary hook must always be restored on failure. A native download read does not authorize any additional generation or paid upscale.

## Review limits

Sixteen sampled frames at two frames per second plus four full-size frames showed the three recognizable block-shaped vinyl characters, Red's hop and confetti. Violet changes eye expression and has a transient mouth-like mark near five seconds that needs full-speed review against the no-mouth requirement. Playback progression and technical decode do not establish continuous motion quality, listening quality or human acceptance.

The earlier unplanned-generation cause remains unestablished. This one clean prompt-entry trial did not reproduce it and does not establish universal input safety. The successful guarded dispatch covers only the exact observed Ingredients setup. No Tool internals, native host agent invocation, account-wide modes or model quality comparison were tested.
