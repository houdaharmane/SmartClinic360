
document.addEventListener("DOMContentLoaded", function () {

    const calendarEl = document.getElementById("calendar");
    const miniCalendarEl = document.getElementById("mini-calendar");

    if (!calendarEl || !miniCalendarEl) return;

    const filtreMedecin =
        document.getElementById("filter-medecin");

    const filtreSpecialite =
        document.getElementById("filter-specialite");

    const filtreStatut =
        document.getElementById("filter-statut");

    const filtreRecherche =
        document.getElementById("filter-search");

    const modal = document.getElementById("rdv-modal");


    // =========================================
    // 1. REGROUPEMENT DES RENDEZ-VOUS
    // =========================================

    function regrouperRendezVous(rendezVous) {

        const groupes = new Map();

        rendezVous.forEach(rdv => {

            // Les rendez-vous ayant le même début
            // et la même fin appartiennent au même groupe

            const cle = rdv.start + "|" + rdv.end;

            if (!groupes.has(cle)) {

                groupes.set(cle, []);

            }

            groupes.get(cle).push(rdv);

        });

        return Array.from(groupes.values()).map(groupe => {

            // Un seul rendez-vous : affichage individuel

            if (groupe.length === 1) {

                return {
                    ...groupe[0],

                    extendedProps: {
                        ...groupe[0].extendedProps,
                        rendezVous: groupe
                    }
                };

            }

            // Plusieurs rendez-vous : affichage regroupé

            return {

                id: "groupe-" + groupe[0].id,

                title: groupe.length + " rendez-vous",

                start: groupe[0].start,

                end: groupe[0].end,

                backgroundColor: "#e8efff",

                borderColor: "#2563eb",

                textColor: "#2563eb",

                extendedProps: {

                    estGroupe: true,

                    nombre: groupe.length,

                    rendezVous: groupe

                }

            };

        });

    }


    // =========================================
    // 2. FENETRE DE DETAILS
    // =========================================

    function afficherDetails(rendezVous) {

        if (!rendezVous || !rendezVous.length) return;

        const titre =
            document.getElementById("rdv-modal-title");

        const date =
            document.getElementById("rdv-modal-date");

        const liste =
            document.getElementById("rdv-modal-list");

        titre.textContent = rendezVous.length === 1
            ? "Détails du rendez-vous"
            : rendezVous.length + " rendez-vous";

        const debut = new Date(rendezVous[0].start);
        const fin = new Date(rendezVous[0].end);

        const formatHeure = {
            hour: "2-digit",
            minute: "2-digit"
        };

        date.textContent =
            debut.toLocaleDateString("fr-FR", {
                weekday: "long",
                day: "numeric",
                month: "long",
                year: "numeric"
            })
            + " • "
            + debut.toLocaleTimeString("fr-FR", formatHeure)
            + " - "
            + fin.toLocaleTimeString("fr-FR", formatHeure);

        liste.replaceChildren();

        const statuts = {
            CONFIRME: "Confirmé",
            ARRIVE: "Arrivé",
            EN_CONSULTATION: "En consultation",
            TERMINE: "Terminé",
            ANNULE: "Annulé",
            ABSENT: "Absent"
        };

        rendezVous.forEach(rdv => {

            const props = rdv.extendedProps;

            const card = document.createElement("div");

            card.className = "rdv-detail-card";

            card.style.borderLeftColor =
                rdv.borderColor || "#2563eb";

            const avatar = document.createElement("div");

            avatar.className = "rdv-patient-avatar";

            avatar.style.backgroundColor =
                rdv.backgroundColor || "#edf3ff";

            avatar.style.color =
                rdv.textColor || "#2563eb";

            avatar.textContent = rdv.title
                .split(" ")
                .filter(Boolean)
                .slice(0, 2)
                .map(mot => mot[0])
                .join("")
                .toUpperCase();

            const informations = document.createElement("div");

            informations.className = "rdv-detail-info";

            const patient = document.createElement("h4");

            patient.textContent = rdv.title;

            const medecin = document.createElement("p");

            medecin.textContent = props.medecin || "";

            const specialite = document.createElement("small");

            specialite.textContent = props.specialite || "";

            const statut = document.createElement("span");

            statut.className = "rdv-status";

            statut.dataset.statut = props.statut;

            statut.textContent =
                statuts[props.statut] || props.statut;

            informations.append(
                patient,
                medecin,
                specialite
            );

            card.append(
                avatar,
                informations,
                statut
            );

            liste.appendChild(card);

        });
document.getElementById("rdv-total").textContent =
    rendezVous.length + " rendez-vous au total";
        modal.showModal();

    }


    // Fermeture de la fenêtre

    document.getElementById("close-rdv-modal")
        .addEventListener("click", function () {

            modal.close();

        });

    modal.addEventListener("click", function (event) {

        if (event.target === modal) {

            modal.close();

        }

    });


    // =========================================
    // 3. CALENDRIER PRINCIPAL
    // =========================================

    const calendar = new FullCalendar.Calendar(calendarEl, {

        initialView: "timeGridDay",

        locale: "fr",

        firstDay: 1,

        timeZone: "local",

        headerToolbar: {
            left: "title today prev,next",
            center: "",
            right: "timeGridDay,timeGridWeek,dayGridMonth"
        },

        buttonText: {
            today: "Aujourd'hui",
            day: "Jour",
            week: "Semaine",
            month: "Mois"
        },

        slotMinTime: "08:00:00",

        slotMaxTime: "18:00:00",

        slotDuration: "00:30:00",

        slotLabelInterval: "01:00:00",

        slotLabelFormat: {
            hour: "2-digit",
            minute: "2-digit",
            hour12: false
        },

        allDaySlot: false,

        nowIndicator: true,

        height: "auto",

        expandRows: false,

        editable: false,

        slotEventOverlap: false,

        eventMinHeight: 28,

        dayMaxEvents: 3,

        moreLinkContent: function (info) {

            return "+" + info.num + " créneaux";

        },


        // =====================================
        // 4. RECUPERATION DEPUIS MONGODB
        // =====================================

        events: async function (
            fetchInfo,
            successCallback,
            failureCallback
        ) {

            try {

                const params = new URLSearchParams({

                    start: fetchInfo.startStr,

                    end: fetchInfo.endStr,

                    medecin: filtreMedecin.value,

                    specialite: filtreSpecialite.value,

                    statut: filtreStatut.value,

                    recherche: filtreRecherche.value

                });

                const response = await fetch(

                    "/secretaire/api/rendez-vous?"
                    + params.toString()

                );

                if (!response.ok) {

                    throw new Error("Erreur de chargement");

                }

                const rendezVous = await response.json();

                const groupes =
                    regrouperRendezVous(rendezVous);

                successCallback(groupes);

            } catch (error) {

                console.error(error);

                failureCallback(error);

            }

        },


        // =====================================
        // 5. DESIGN DES BLOCS
        // =====================================

        eventContent: function (info) {

            const props = info.event.extendedProps;

            const container = document.createElement("div");

            container.className = "calendar-rdv-content";

            const titre = document.createElement("strong");

            titre.textContent = props.estGroupe
                ? props.nombre + " RDV"
                : info.event.title;

            const details = document.createElement("small");

            details.textContent = props.estGroupe
                ? "Voir les détails"
                : props.medecin || "";

            container.append(titre, details);

            return {

                domNodes: [container]

            };

        },


        // =====================================
        // 6. CLIC SUR UN RENDEZ-VOUS
        // =====================================

        eventClick: function (info) {

            afficherDetails(
                info.event.extendedProps.rendezVous
            );

        }

    });

let dateSelectionnee = new Date().toLocaleDateString("sv-SE");

function actualiserDateSelectionnee() {

    document.querySelectorAll(
        "#mini-calendar .fc-daygrid-day"
    ).forEach(cellule => {

        cellule.classList.toggle(
            "date-selectionnee",
            cellule.dataset.date === dateSelectionnee
        );

    });

}
    // =========================================
    // 7. MINI-CALENDRIER
    // =========================================

    const miniCalendar = new FullCalendar.Calendar(
        miniCalendarEl, {

            initialView: "dayGridMonth",

            locale: "fr",

            firstDay: 1,

            headerToolbar: {
                left: "title",
                center: "",
                right: "prev,next"
            },

            height: "auto",

            fixedWeekCount: false,

            showNonCurrentDates: false,

            dayHeaderFormat: {
                weekday: "short"
            },

        dateClick: function (info) {

    dateSelectionnee = info.dateStr;

    calendar.changeView(
        "timeGridDay",
        info.dateStr
    );

    actualiserDateSelectionnee();

},

datesSet: function () {

    actualiserDateSelectionnee();

}
        }
    );

 calendar.on("datesSet", function () {

    dateSelectionnee = calendar.getDate()
        .toLocaleDateString("sv-SE");

    miniCalendar.gotoDate(calendar.getDate());

    actualiserDateSelectionnee();

});

    // =========================================
    // 8. FILTRES
    // =========================================

    [
        filtreMedecin,
        filtreSpecialite,
        filtreStatut
    ].forEach(filtre => {

        filtre.addEventListener("change", function () {

            calendar.refetchEvents();

        });

    });

    let searchTimeout;

    filtreRecherche.addEventListener("input", function () {

        clearTimeout(searchTimeout);

        searchTimeout = setTimeout(function () {

            calendar.refetchEvents();

        }, 300);

    });


    // Réinitialisation

    document.getElementById("reset-filters")
        .addEventListener("click", function () {

            filtreMedecin.value = "";

            filtreSpecialite.value = "";

            filtreStatut.value = "";

            filtreRecherche.value = "";

            calendar.refetchEvents();

        });


    // =========================================
    // 9. VOIR TOUS LES MEDECINS
    // =========================================

    const seeAllButton =
        document.getElementById("see-all-doctors");

    const doctorList =
        document.querySelector(".doctor-list");

    if (seeAllButton && doctorList) {

        seeAllButton.addEventListener("click", function () {

            const expanded =
                doctorList.classList.toggle("expanded");

            seeAllButton.textContent = expanded
                ? "Voir moins"
                : "Voir tous les médecins";

            seeAllButton.setAttribute(
                "aria-expanded",
                String(expanded)
            );

        });

    }


    miniCalendar.render();

    calendar.render();

});
