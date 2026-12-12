
document.addEventListener("DOMContentLoaded", function () {

    // ==========================================
    // INITIALISATION DES ICONES LUCIDE
    // ==========================================

    if (window.lucide) {
        window.lucide.createIcons();
    }


    // ==========================================
    // SELECTION DES UTILISATEURS
    // ==========================================

    const selectionGenerale = document.getElementById("selectAllUsers");

    const casesUtilisateurs = Array.from(
        document.querySelectorAll(".user-checkbox")
    );

    // Selectionner ou deselectionner tous les utilisateurs
    if (selectionGenerale) {

        selectionGenerale.addEventListener("change", function () {

            casesUtilisateurs.forEach(function (caseUtilisateur) {
                caseUtilisateur.checked = selectionGenerale.checked;
            });

            selectionGenerale.indeterminate = false;

        });

    }

    // Mettre a jour la selection generale
    casesUtilisateurs.forEach(function (caseUtilisateur) {

        caseUtilisateur.addEventListener("change", function () {

            if (!selectionGenerale) return;

            const nombreSelectionne = casesUtilisateurs.filter(
                function (element) {
                    return element.checked;
                }
            ).length;

            selectionGenerale.checked =
                casesUtilisateurs.length > 0 &&
                nombreSelectionne === casesUtilisateurs.length;

            selectionGenerale.indeterminate =
                nombreSelectionne > 0 &&
                nombreSelectionne < casesUtilisateurs.length;

        });

    });


    // ==========================================
    // EXPORTATION DES UTILISATEURS EN CSV
    // ==========================================

    const boutonExportation = document.getElementById("exportUsersBtn");

    if (boutonExportation) {

        boutonExportation.addEventListener("click", function () {

            const tableauUtilisateurs =
                document.getElementById("usersTable");

            if (!tableauUtilisateurs) {
                console.error("Tableau des utilisateurs introuvable.");
                return;
            }

            const lignes = Array.from(
                tableauUtilisateurs.querySelectorAll("tr")
            );

            if (lignes.length === 0) {
                alert("Aucune donnee a exporter.");
                return;
            }

            const donneesCSV = lignes.map(function (ligne) {

                const cellules = Array.from(
                    ligne.querySelectorAll("th, td")
                );

                // Ignorer la premiere et la derniere colonne
                const cellulesUtiles = cellules.slice(1, -1);

                return cellulesUtiles.map(function (cellule) {

                    const contenu = cellule.innerText
                        .trim()
                        .replace(/\s+/g, " ")
                        .replace(/"/g, '""');

                    return '"' + contenu + '"';

                }).join(",");

            }).join("\r\n");


            // Creer le fichier CSV
            const fichierCSV = new Blob(
                ["\uFEFF" + donneesCSV],
                {
                    type: "text/csv;charset=utf-8;"
                }
            );

            const adresseFichier =
                URL.createObjectURL(fichierCSV);

            const lienTelechargement =
                document.createElement("a");

            lienTelechargement.href = adresseFichier;

            lienTelechargement.download =
                "smartclinic_utilisateurs.csv";

            document.body.appendChild(lienTelechargement);

            lienTelechargement.click();

            lienTelechargement.remove();

            URL.revokeObjectURL(adresseFichier);

        });

    }


    // ==========================================
    // ACCES RAPIDE AUX FILTRES
    // ==========================================

    const boutonInformationsFiltres =
        document.getElementById("filterInfoBtn");

    if (boutonInformationsFiltres) {

        boutonInformationsFiltres.addEventListener("click", function () {

            const barreFiltres =
                document.querySelector(".users-toolbar");

            if (barreFiltres) {

                barreFiltres.scrollIntoView({
                    behavior: "smooth",
                    block: "center"
                });

            } else {

                console.warn("Barre des filtres introuvable.");

            }

        });

    }


    // ==========================================
    // CONFIRMATION DE SUPPRESSION
    // ==========================================

    const formulairesSuppression =
        document.querySelectorAll(".delete-form");

    formulairesSuppression.forEach(function (formulaire) {

        formulaire.addEventListener("submit", function (evenement) {

            const confirmation = confirm(
                "Voulez-vous vraiment supprimer cet utilisateur ? Cette action est irreversible."
            );

            if (!confirmation) {
                evenement.preventDefault();
            }

        });

    });


    // ==========================================
    // CONFIRMATION DE CHANGEMENT DE STATUT
    // ==========================================

    const formulairesStatut =
        document.querySelectorAll(".status-form");

    formulairesStatut.forEach(function (formulaire) {

        formulaire.addEventListener("submit", function (evenement) {

            const confirmation = confirm(
                "Voulez-vous vraiment modifier le statut de cet utilisateur ?"
            );

            if (!confirmation) {
                evenement.preventDefault();
            }

        });

    });


    // ==========================================
    // REINITIALISATION DE LA SELECTION
    // ==========================================

    const boutonReinitialisation =
        document.getElementById("resetSelectionBtn");

    if (boutonReinitialisation) {

        boutonReinitialisation.addEventListener("click", function () {

            casesUtilisateurs.forEach(function (caseUtilisateur) {
                caseUtilisateur.checked = false;
            });

            if (selectionGenerale) {
                selectionGenerale.checked = false;
                selectionGenerale.indeterminate = false;
            }

        });

    }

});
