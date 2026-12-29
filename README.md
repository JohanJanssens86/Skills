# Matt Pocock-skills voor Codex

Deze repository bevat zeventien skills voor Codex: `domain-modeling`,
`grilling`, `grill-me`, `grill-with-docs`, `to-spec`, `setup-matt-pocock-skills`,
`to-tickets`, `implement-spec`, `tdd`, `code-review`, `projectinitiatie`, `to-xray`, `architect-review`,
`diagnosing-bugs`, `writing-for-agents`, `codebase-design` en `improve-codebase-architecture`.

Bron: [mattpocock/skills](https://github.com/mattpocock/skills) (MIT, zie `docs/LICENSE-mattpocock-skills.txt`),
bijgewerkt tot en met 28 december 2026. De lokale
aanpassingen vervangen Claude-specifieke aanroepen door Codex-instructies.
`projectinitiatie` is een eigen uitbreiding op basis van de aangeleverde
initiatietemplate en het aanvullende invulvoorbeeld.

## Installeren op Windows

Installeer Git en Codex en voer in PowerShell uit:

```powershell
git clone https://github.com/JohanJanssens86/Skills.git
cd Skills
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -InstallGitHubCli
```

Het script installeert de skills in `$CODEX_HOME/skills`, of in
`%USERPROFILE%/.codex/skills` als `CODEX_HOME` niet ingesteld is. Bestaande versies
worden eerst bewaard in de naastgelegen map `skill-backups`. Andere skills blijven
behouden. `-InstallGitHubCli` installeert GitHub CLI via winget als dat nodig is.

Herstart Codex en open een nieuwe terminal. Meld je op elke machine afzonderlijk aan:

```powershell
gh auth login
```

Aanmeldgegevens worden niet in deze repository opgeslagen.

## Installeren in Claude Code

De repository is ook een Claude Code-plugin. Voer in Claude Code (CLI, desktop
of claude.ai/code) uit:

```
/plugin marketplace add JohanJanssens86/Skills
/plugin install johan-skills@johan-skills
```

De skills heten daarna bijvoorbeeld `/johan-skills:grill-me`. Waar de instructies
`$naam` noemen (Codex-notatie), gebruik je in Claude Code `/naam`. Skills die in
Codex alleen expliciet aangeroepen worden, hebben `disable-model-invocation: true`.

Zonder plugin kun je ze als persoonlijke skills kopiëren naar `~/.claude/skills`
(macOS/Linux):

```bash
./install.sh
```

Of op Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Destination "$env:USERPROFILE\.claude\skills"`.
Let op: de persoonlijke skill `code-review` overschaduwt dan de ingebouwde
`/code-review` van Claude Code; via de plugin heeft ze een eigen namespace.

## Gebruiken in een project

Roep `$setup-matt-pocock-skills` expliciet aan in het doelproject. Deze skill stelt
de issue tracker en de locatie van domeindocumentatie voor dat project in.
De instellingen in `docs/agents/` van deze repository verwijzen naar
`JohanJanssens86/Skills`; kopieer ze niet blind naar een ander project.

Gebruik `$grill-me` voor een ontwerpinterview, `$grill-with-docs` om daarbij
begrippen en beslissingen vast te leggen, en `$to-spec` om de besproken specificatie
te publiceren. Bij GitHub Issues moet het label `ready-for-agent` bestaan:

```powershell
gh label create ready-for-agent --repo OWNER/REPO --color 0E8A16 --description "Ready for implementation by an agent"
```

In `JohanJanssens86/Skills` is dit label al aanwezig. De `triage`-skill is niet
onderdeel van deze bundel.

Gebruik `$implement-spec` met een verwijzing naar een specificatie en de
bijbehorende tickets met afhankelijkheden. De skill laat subagents de tickets
implementeren in afzonderlijke worktrees, brengt het resultaat samen op een
integratiebranch en gebruikt `tdd` en `code-review`. De werkafspraken voor het
aansturen van agents (limieten, briefs, merge train, beeldcontrole, herwerk)
staan in `skills/implement-spec/coordination.md`. Een nieuw of
sterk veranderd scherm krijgt eerst een ontwerp, dan jouw keuze, dan de bouw en
één UX-controle: zie `skills/implement-spec/ui-screens.md`. Een UX-agent bekijkt
elk scherm vóór jij het ziet, ook na een kleine wijziging. Komt een onderwerp
voor de derde keer terug, dan volgt geen nieuwe kleine fix maar een blik op de
basis: zie `skills/implement-spec/root-cause.md`. Maak de tickets vooraf met
`$to-tickets`: die skill splitst de specificatie in uitvoerbare tickets met
afhankelijkheden en publiceert de goedgekeurde indeling naar de tracker.
De volledige workflow is `$grill-with-docs` → `$to-spec` → `$to-tickets` →
`$implement-spec`. Het installeren voert geen specificatie uit.

Gebruik `$architect-review` voor een leesbare analyse van waar de tijd van het werk naartoe gaat (builds, tests, simulaties, agents, merge trains), met gerangschikte voorstellen om te versnellen. `implement-spec` start deze review zelf twee keer per dag zolang agents lopen.

Gebruik `$diagnosing-bugs` voor een hardnekkige fout, `$writing-for-agents` om skills en opdrachten voor agents te schrijven of in te korten, en `$improve-codebase-architecture` voor een verslag met zwakke plekken in de code (het gebruikt de begrippen van `$codebase-design`).

Gebruik `$projectinitiatie` voor een kritisch vraag-en-antwoordinterview dat
eindigt in een zo volledig mogelijk ingevulde initiatietemplate. De skill bevat
de oorspronkelijke PDF en een bewerkbare Markdowntemplate. Inschattingen worden
verdeeld over Analyse, Testing en Development: eerst 20% marge bij de werkdagen,
daarna T-shirt sizing (S <10d, M 10-<20d, L 20-<40d, XL 40-80d, XXL >80d).
De marge wordt intern verwerkt en niet afzonderlijk getoond. Ontbrekende gegevens
blijven zichtbaar als open punten. Het resultaat is een beknopt lokaal
initiatiedocument in Markdown, na inhoudelijke bevestiging altijd ook als
downloadbare PDF. Er worden geen specificatie of tickets gepubliceerd.

Gebruik `$to-xray` met een specificatiebestand, GitHub-issue of URL om manuele
testgevallen voor Xray Cloud te maken. De skill levert een CSV voor de Xray
Test Case Importer en een Markdownrapport met dekking, open vragen en
importinstructies. Er wordt niets automatisch geïmporteerd in Jira/Xray.
Standaard is er geen maptoewijzing; geef desgewenst
`--test-repository "Map/Submap"` op. Deze skill is aangeleverd door een collega
en aangepast voor Codex; ze wordt alleen expliciet aangeroepen.

Voor installatie in de persoonlijke `.agents/skills`-map gebruik je
`powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Destination "$env:USERPROFILE\.agents\skills"`.

## Bijwerken

```powershell
git pull --ff-only
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1
```

Herstart daarna Codex. Voor een preview gebruik je `-WhatIf`; voor een andere
installatiemap gebruik je `-Destination C:\pad\naar\skills`.
