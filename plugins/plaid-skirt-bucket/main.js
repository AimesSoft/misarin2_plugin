/**
 * MisaRin2 Official Plugin: Plaid Skirt Bucket Textures (plaid-skirt-bucket)
 *
 * Supplies curated JK academy tartan / plaid fabric presets via `bucket_textures.json`
 * and exposes quick menu actions to switch the Bucket Fill tool into Plaid mode or open
 * the host's procedural Plaid Pattern Editor.
 */

"use strict";

const PLUGIN_ID = "plaid-skirt-bucket";

/**
 * Triggered when the user invokes one of this plugin's registered menu items.
 * @param {string} actionId
 * @param {Record<string, unknown>} [payload]
 */
async function onMenuAction(actionId, payload) {
  const params = payload || {};

  if (actionId === "use_plaid_bucket") {
    await bern.cli("misarin.select_tool", { tool: "bucket" });
    await bern.cli("misarin.set_bucket_texture", { texture: "plaid" });
    if (typeof params.preset_id === "string" && params.preset_id.trim()) {
      await bern.cli("misarin.set_bucket_plaid_preset", {
        preset_id: params.preset_id.trim(),
      });
    }
    return { ok: true, action: actionId };
  }

  if (actionId === "open_plaid_editor") {
    await bern.cli("misarin.select_tool", { tool: "bucket" });
    await bern.cli("misarin.set_bucket_texture", { texture: "plaid" });
    const presetId =
      typeof params.preset_id === "string" ? params.preset_id.trim() : "";
    await bern.cli("misarin.open_bucket_plaid_editor", {
      preset_id: presetId,
    });
    return { ok: true, action: actionId, preset_id: presetId };
  }

  return { ok: false, error: `Unknown menu action: ${actionId}` };
}

if (typeof globalThis !== "undefined") {
  globalThis.__misarinPlugins = globalThis.__misarinPlugins || {};
  globalThis.__misarinPlugins[PLUGIN_ID] = {
    onMenuAction,
  };
}
