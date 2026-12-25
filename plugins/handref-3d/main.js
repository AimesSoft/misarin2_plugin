// MisaRin2 Plugin: HandRef 3D 手部与服装参考 (handref-3d)
// 通过宿主扩展的 host3d_handref_* 原语驱动 3D 手部姿势、服装布料模拟、照片识手、悬浮参考小窗与画布烘焙。

const PLUGIN_ID = "handref-3d";

async function onMenuAction(actionId, _payload) {
  switch (actionId) {
    case "open_hand_card":
      return await bern.cli("misarin.host3d_handref_open_card", {
        subject: "hands",
      });
    case "open_garment_card":
      return await bern.cli("misarin.host3d_handref_open_card", {
        subject: "upper",
      });
    case "open_studio":
    default:
      return await bern.cli("misarin.host3d_handref_open_studio", {
        subject: "",
      });
  }
}

async function onCardAction(cardId, actionId, _payload) {
  switch (actionId) {
    case "cycle_shading":
      return await bern.cli("misarin.host3d_handref_card_cycle_shading", {
        card_id: cardId,
      });
    case "open_studio":
      return await bern.cli("misarin.host3d_handref_card_open_studio", {
        card_id: cardId,
      });
    case "bake":
      return await bern.cli("misarin.host3d_handref_card_bake_to_canvas", {
        card_id: cardId,
      });
    case "reset_camera":
      return await bern.cli("misarin.host3d_viewport_reset", {
        viewport_id: "handref:card:" + cardId,
      });
    case "close":
      return await bern.cli("misarin.plugin_close_floating_card", {
        card_id: cardId,
      });
    default:
      return { ok: false, error: `Unknown card action: ${actionId}` };
  }
}

async function onModalAction(_modalId, actionId, _payload) {
  switch (actionId) {
    case "close":
      return await bern.cli("misarin.close_dialog", {});
    default:
      return { ok: false, error: `Unknown modal action: ${actionId}` };
  }
}

globalThis.__misarinPlugins = globalThis.__misarinPlugins || {};
globalThis.__misarinPlugins[PLUGIN_ID] = {
  onMenuAction,
  onCardAction,
  onModalAction,
};
