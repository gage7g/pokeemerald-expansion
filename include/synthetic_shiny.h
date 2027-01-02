#ifndef GUARD_SYNTHETIC_SHINY_H
#define GUARD_SYNTHETIC_SHINY_H

// Shining Helix: Helix's synthetic shinies. A synthetic shiny is a shiny Pokemon with
// MON_DATA_IS_SYNTHETIC set; it shows a custom "wrong" palette instead of the official shiny one.
// Palettes come from dev_scripts/synthetic_shinies/make_palettes.py (synthetic.pal files).

// Returns the synthetic shiny palette for this species, or NULL if it has none
// (a synthetic shiny without one just shows its normal shiny palette).
const u16 *GetSyntheticShinyPalette(enum Species species);

void Script_MakePartyMonSynthetic(void);
// VAR_0x8004 = local id of a Pokemon object on this map, VAR_0x8005 = its species.
// Recolors that object with its synthetic overworld palette (cutscenes).
void Script_MakeObjectSynthetic(void);

// The synthetic overworld palette if the current map shows its shinies that way (cells of Magmaw), or NULL.
const u16 *GetSyntheticOverworldPaletteForMap(u16 species);

#endif // GUARD_SYNTHETIC_SHINY_H
