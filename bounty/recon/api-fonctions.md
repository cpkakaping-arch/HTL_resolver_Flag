# Carte de l'API PRONOTE — extraite des bundles du client (27/10/2026)

**Méthode.** Chaque classe de requête du bundle différé s'enregistre sous son nom de fonction
d'API par un appel `ObjetRequeteXxx.inscrire('NomFonction')`. Extraction par expression régulière
`\.inscrire\(['"]([A-Za-z0-9_]+)['"]\)` sur `professeur_defer.js` (11,4 Mo) : **284 fonctions**.

C'est la liste exhaustive des fonctions appelables par le client professeur. Elle permet de cibler
les tests de contrôle d'accès sans deviner : chaque nom est un point d'entrée réel du serveur.

## Liste complète (284)

```
AbsencesGrille AccesSecurisePageProfil AffectationAutomatiqueElementsProgrammes AideContextuelleDyn
BilanCompetencesParMatiere BilanFinDeCycle BilanParDomaine BulletinBIA BulletinCompetences CDTPlanning
CalculAutoNotesSelonCompetences CalculCompetencesLivretScolaire Casier CasierResultats CategorieEvaluation
CentraleNotifications Commissions CompetencesGrilles CompetencesNumeriques CopieQCM CoursNonAssures
CreationDevoirDNL CreneauxLibres DeposerCorrigesEleves DestinatairesParCriteres DetailAbsences
DetailEvaluationsCompetences DetailService DetailsPIEleve DocumentsEleve DonneesEditionInformation
EvaluationAccueilStage EvaluationCours ExportLSUHtml ExportQCM FicheCDT FicheCours FicheEleve
ForumPedagogique GenerationExportLSU GenerationPDF GenerationURLRecherchePartenaire
GenererFichiersResultatsSondage GestionCloudIndex GestionCloudIndexAsync Incidents InfoModifierMatiereCours
JetonAppliMobile ListeAppreciations ListeAuteurCommentaireLivret ListeAvisProfesseurs
ListeCDTPourRattachement ListeCDTProgressions ListeCompetencesLivretScolaire ListeCompetencesQCM
ListeContenuTAFsEtContenus ListeConvocationsEleve ListeCreneauxAppelsInternat ListeDevoirSurTable
ListeDisciplinesLivret ListeElementsProgramme ListeEleves ListeElevesBIA ListeElevesGAEV
ListeElevesPourLesRessourcesALaDate ListeElevesSansCours ListeEtapesDemarcheRechercheDeStage
ListeEvaluations ListeMateriels ListeMatieres ListeMatieresPourSaisieEDT ListeMatieresPublicsCDTPlanning
ListeMemosEleves ListeMessagerie ListeMessages ListeOffresStages ListePaliers ListePeriodes ListePersonnels
ListePiliers ListeProfesseurs ListePunitions ListeQCMQuestions ListeRechercheDeStage ListeRegimesEleve
ListeRessources ListeRessourcesDEvalPourDuplication ListeSalles ListeServices ListeServicesDEvalPourRemplacement
ListeSessionsDeStage ListeSondagesDeBiblioEtablissement ListeStagiaires ListeTousLesThemes
ListeTousPiliersDeCompetence ListeTravauxRendus ListesSaisiesPourIncidents LivretScolaire
MethodeCalculMoyenne Navigation NiveauxDeMaitriseParMatiere OrdonnerListeCompetences
OrdonnerListeElementsProgramme PageAccueil PageActualites PageActualitesResultats PageAgenda
PageApprBulletin PageAppreciationFinDeStage PageAppreciationsBulletinParEleve PageAppreciationsGenerales
PageAssistantSaisieAppreciations PageBulletins PageCahierDeTexte PageCompetencesParEvaluation PageDossiers
PageDossiers_Fenetre PageEmploiDuTemps PageEmploiDuTemps_DomainePresence PageFicheBrevet PageInfosPerso
PageMenus PageNotes PageOrientations PageReleve PageSaisieAbsences PageSaisieAbsences_General
PageSaisieCahierDeTextes PageSaisieCahierDeTextes_General PageSaisieCarnetCorrespondance
PageSuiviPluriannuel PageSuivisAbsenceRetard PageTrombinoscope ParcoursEducatif PreferenceMessagerie
ProgrammerDevoirEvaluationCDT ProgrammesBO QCMPourCDT_InfosCours RDV RecapAbsencesEleves RecapDevoirRendu
RecapFeuilleAppel RecapPunitions RecapitulatifExportLSU RecapitulatifMention RecapitulatifMissionsProf
RecapitulatifScolarite RecapitulatifVSEleve RechercheEntreprise ReleveDEvaluations RemplacementsEnseignants
RencontrePlanning RencontresParentsProfs RessourceEDT RessourcePedagogique RessourcesSaisieCours
ResultatsClasses ResultatsQCM SaisieAbsences SaisieAbsencesGrille SaisieAccepterReglement SaisieAccueil
SaisieAccuseReceptionDocument SaisieActualites SaisieActualitesNotification SaisieAgenda SaisieAppelInternat
SaisieAppliMobile SaisieAppreciation SaisieAppreciationFinDeStage SaisieAssistantSaisie SaisieAvisProfesseur
SaisieAvisProfesseurParcoursup SaisieBilanCompetencesParMatiere SaisieBilanFinDeCycle SaisieBilanParDomaine
SaisieBulletin SaisieBulletinCompetences SaisieCDTProgressions SaisieCahierDeTextes SaisieCarnetCorrespondance
SaisieCasier SaisieCategorieEvaluation SaisieCommission SaisieCompetencesGrilles SaisieCompetencesNumeriques
SaisieConsultationDocument SaisieContactVieScolaire SaisieConvocationVieScolaire SaisieCopieCDTSurDossier
SaisieCours SaisieCreneauxLibres SaisieDetailEvaluationsCompetences SaisieDossiersVieScolaire SaisieECTS
SaisieElectionVotant SaisieElementsProgramme SaisieElevesGAEV SaisieEltsPgme SaisieEtiquetteMessage
SaisieEtiquettesQCM SaisieEvaluations SaisieEvenementRappel SaisieEvolution SaisieExportFichierProf
SaisieFicheBrevet SaisieFicheEleve SaisieFicheStage SaisieFichierResultatsSondage SaisieForumPedagogique
SaisieGestionAPEleve SaisieImportFichierProf SaisieIncidents SaisieInformations SaisieLibelleCours
SaisieListeDiffusion SaisieListePunitions SaisieListeThemes SaisieLivretScolaire SaisieMemoEleve
SaisieMessage SaisieModifierPresenceEleveDansCours SaisieMotifs SaisieMoyNR SaisieNoteLSU SaisieNotes
SaisieNotesUnitaire SaisieOrientations SaisieParamSynchroAppClasse SaisieParametresUtilisateurBase
SaisieParametresiCal SaisieParcoursEducatifs SaisiePenseBete SaisiePositionnement SaisiePreferenceMessagerie
SaisiePreferencesRessourcesKiosque SaisieQCM SaisieQCMDevoir SaisieQCMEvaluation SaisieQCMPourCDT
SaisieQCMQuestionNote SaisieQCMReponses SaisieQCMResultat SaisieRattachementCDT SaisieRdv
SaisieRecapitulatifLSU SaisieRechercheDeStage SaisieRechercheKiosque SaisieReleveDEvaluations
SaisieRemplacementsEnseignants SaisieRencontreAEuLieu SaisieRencontreDesiderata SaisieRencontreIndisponibilites
SaisieRessourcePedagogique SaisieSousServices SaisieStatutConnexion SaisieSuivisAbsenceRetard
SaisieSuppressionQCM SaisieTAF SaisieTAFARendre SaisieTAFARendreEleve SaisieTAFFaitEleve
SaisieTravauxIntendance SaisieURLPartenaire SaisieURLPartenaireCDI SaisieURLSSOVoteElec SaisieVieScolaire
SaisieVisio SessionRencontres SuiviElevesTutores SuiviResultatsCompetences TelechargerCopiesEleves
TransformationFlux TravauxIntendance URLSignataire ValidationAutoCompetences ValidationAutoPositionnement
VerificationOrientations VisioAttente donneesContenusCDT donneesSaisieMesure listElevesDExecQCM
listeClassesGroupes listeQCM
```

## Fonctions retenues pour les tests de contrôle d'accès vertical

| Fonction | Ce qu'elle expose | Profil visé depuis |
|---|---|---|
| `FicheEleve` | Fiche individuelle d'un élève | Élève |
| `DocumentsEleve` | Documents administratifs d'un élève | Élève |
| `DetailsPIEleve` | Projet individuel (PAI/PAP/PPS) | Élève |
| `Casier` / `CasierResultats` | Dossier de suivi de l'élève | Élève |
| `ListePersonnels` / `ListeProfesseurs` | Annuaire du personnel | Élève |
| `ListeEleves` | Liste des élèves (déjà refusée) | Élève |
| `RecapAbsencesEleves` / `RecapPunitions` | Absences/punitions d'un élève | Élève |
| `DestinatairesParCriteres` | Annuaire pour la messagerie | Élève |
| `CentraleNotifications` | Flux de notifications | Élève |
| `ResultatsClasses` / `PageReleve` | Résultats par classe | Élève |
| `RecapScolarite` / `RecapitulatifScolarite` | Scolarité complète | Prof |
| `SaisieCasier`, `SaisieFicheEleve` | Écriture sur dossier d'élève | Prof |
| `ExportLSUHtml` / `GenerationExportLSU` | Export de bulletins (LSU) | Prof |
| `PorteesAPartager` (n/a), `SaisieVieScolaire` | Écritures vie scolaire | Prof |
| `JetonAppliMobile` | Jeton pour l'application mobile | Élève |
