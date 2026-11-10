#import "../lib.typ": *

// Slajd 15: H3a jak badamy
#modul-metoda(
  n: 15,
  modul: "Moduł 5 · staranność bio (H3a)",
  title: [Regułę i margines dla H3a ustaliliśmy z góry; wiemy, czego nie umiemy zidentyfikować],
  pytanie: [Czy niepuste bio odbiorcy wiąże się z prawym swipe'em?],
  zmienne: [OR dla niepustego bio: M1 (GLMM), M2 (pooled), M3 (efekty stałe nadawcy).],
  zabezp: [Margines zera: OR #c("h3a-margin-lo")–#c("h3a-margin-hi"), minimalny wykrywalny efekt: OR #c("h3a-mde"), wrażliwość S1–S8.],
  status: [Pre-rejestrowana reguła etykiet: "potwierdzony" = różny od zera. Kontrola aktywności: post hoc.],
  poprawnie: [Etykieta prześledzona z regułą, z flagą marginesu.],
  dowod: [`docs/h3a/audit-fixes-2026-11-09.md`, Z1],
  slabosc: [M4 niewykonalne: #c("h3a-m4-eligible") odbiorców przy progu #c("h3a-m4-threshold").],
  source: "docs/h3a/audit-fixes-2026-11-09.md; docs/preprint/HUMAN_REVIEW.md #12, #15",
)

// Slajd 16: H3a wynik
#modul-wynik(
  n: 16,
  modul: "Moduł 5 · staranność bio (H3a)",
  title: [Związek bio z prawym swipe'em jest niezerowy, ale jego wielkość niepewna],
  steps: ((fig: "F5_s3"),),
  jak: [OR M2 #cv("h3a-m2"), M1 #c("h3a-m1"), M3 #c("h3a-m3"). Po kontroli aktywności: #c("h3a-activity-m2").],
  nie: [Związek, nie efekt; bez identyfikacji w obrębie odbiorcy. Górna granica 90% CI (#c("h3a-m2-hi90")) przekracza margines.],
  chips: chip-row(("h3a-m2", "h3a-activity-m2")),
  source: "reports/figures/captions.md (F5); F5_s3.svg",
)
