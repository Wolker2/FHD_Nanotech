# FHD_Nanotech v2.0.5 — Source Package

Space Rangers HD: A War Apart (SRHD / КР2HD) mod by **Prolog_D**.

## v2.0.5 Critical Fix
- Fixed total game freeze (engine deadlock blocking even Alt+F4) when the Lv.20 God selection notice (or Lv.40 notice) fired during a space turn (`Tick` / `GrantXP`): replaced blocking `MessageBox(...)` calls in `CheckLv20Notice` and `CheckLv40Notice` with the native non-blocking `FHDNT_Lv40Notice` UI panel shown safely on the `Ship` form, and guarded `GuardSlotArts` `MessageBox` calls to `CurrentForm()=='Ship'`.
