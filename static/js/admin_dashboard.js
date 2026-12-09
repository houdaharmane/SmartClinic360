
/* ==========================================
   SMARTCLINIC360 - ADMIN DASHBOARD
   Connected to Flask / MongoDB
========================================== */

document.addEventListener("DOMContentLoaded", function () {

    // ======================================
    // 1. INITIALISATION DES ICONES
    // ======================================

    function initializeIcons() {
        if (window.lucide &&
            typeof window.lucide.createIcons === "function") {
            window.lucide.createIcons();
        }
    }

    initializeIcons();


    // ======================================
    // 2. DONNEES VENANT DE FLASK
    // ======================================

    const dashboardData = window.dashboardData || {};

    const moisLabels = dashboardData.moisLabels || [];
    const rendezVousParMois = dashboardData.rendezVousParMois || [];

    const servicesLabels = dashboardData.servicesLabels || [];
    const servicesData = dashboardData.servicesData || [];

    const totalRendezVous = Number(
        dashboardData.totalRendezVous || 0
    );


    // ======================================
    // 3. ANIMATION DES COMPTEURS
    // ======================================

    const counters = document.querySelectorAll("[data-count]");

    counters.forEach(counter => {

        const target = Number(counter.dataset.count) || 0;
        const duration = 1200;
        const startTime = performance.now();

        function animateCounter(currentTime) {

            const progress = Math.min(
                (currentTime - startTime) / duration,
                1
            );

            const eased = 1 - Math.pow(1 - progress, 3);
            const current = Math.floor(target * eased);

            counter.textContent = current.toLocaleString("fr-FR");

            if (progress < 1) {
                requestAnimationFrame(animateCounter);
            } else {
                counter.textContent = target.toLocaleString("fr-FR");
            }
        }

        requestAnimationFrame(animateCounter);
    });


    // ======================================
    // 4. CHARGEMENT DE CHART.JS
    // ======================================

    function loadChartLibrary() {

        return new Promise((resolve, reject) => {

            if (window.Chart) {
                resolve();
                return;
            }

            const script = document.createElement("script");

            script.src =
                "https://cdn.jsdelivr.net/npm/chart.js";

            script.onload = resolve;

            script.onerror = () => {
                reject(new Error("Impossible de charger Chart.js"));
            };

            document.head.appendChild(script);
        });
    }


    // ======================================
    // 5. VARIABLES DES GRAPHIQUES
    // ======================================

    let appointmentsChart = null;
    let servicesChart = null;


    // ======================================
    // 6. CREATION DES GRAPHIQUES
    // ======================================

    async function initializeCharts() {

        try {

            await loadChartLibrary();

            // ----------------------------------
            // APPOINTMENTS LINE CHART
            // ----------------------------------

            const appointmentsCanvas =
                document.getElementById("appointmentsChart");

            if (appointmentsCanvas) {

                appointmentsChart = new Chart(
                    appointmentsCanvas,
                    {
                        type: "line",

                        data: {
                            labels: moisLabels,

                            datasets: [{
                                label: "Rendez-vous",

                                data: rendezVousParMois,

                                borderColor: "#2165e8",

                                backgroundColor:
                                    "rgba(33,101,232,0.14)",

                                borderWidth: 3,

                                pointRadius: 4,

                                pointHoverRadius: 7,

                                pointBackgroundColor: "#ffffff",

                                pointBorderColor: "#2165e8",

                                pointBorderWidth: 3,

                                fill: true,

                                tension: 0.4
                            }]
                        },

                        options: {

                            responsive: true,

                            maintainAspectRatio: false,

                            animation: {
                                duration: 1200,
                                easing: "easeOutQuart"
                            },

                            interaction: {
                                intersect: false,
                                mode: "index"
                            },

                            plugins: {

                                legend: {
                                    display: false
                                },

                                tooltip: {
                                    backgroundColor: "#10234b",
                                    padding: 12,
                                    cornerRadius: 10,
                                    displayColors: false
                                }
                            },

                            scales: {

                                y: {
                                    beginAtZero: true,

                                    ticks: {
                                        precision: 0,
                                        color: "#64708a"
                                    },

                                    grid: {
                                        color: "#edf0f6"
                                    },

                                    border: {
                                        display: false
                                    }
                                },

                                x: {

                                    ticks: {
                                        color: "#47536c"
                                    },

                                    grid: {
                                        display: false
                                    },

                                    border: {
                                        display: false
                                    }
                                }
                            }
                        }
                    }
                );
            }


            // ----------------------------------
            // SERVICES DOUGHNUT CHART
            // ----------------------------------

            const servicesCanvas =
                document.getElementById("servicesChart");

            if (servicesCanvas) {

                const colors = [
                    "#2165e8",
                    "#347fe9",
                    "#68a9ed",
                    "#9bc9f3",
                    "#d7e8fa",
                    "#7b83eb",
                    "#50b8aa",
                    "#f0b45a",
                    "#e58c9b",
                    "#8a9bb5"
                ];

                servicesChart = new Chart(
                    servicesCanvas,
                    {
                        type: "doughnut",

                        data: {

                            labels: servicesLabels,

                            datasets: [{
                                data: servicesData,

                                backgroundColor: servicesLabels.map(
                                    (_, index) =>
                                        colors[index % colors.length]
                                ),

                                borderWidth: 0,

                                hoverOffset: 8
                            }]
                        },

                        options: {

                            responsive: true,

                            maintainAspectRatio: false,

                            cutout: "65%",

                            animation: {
                                animateRotate: true,
                                animateScale: true,
                                duration: 1200
                            },

                            plugins: {

                                legend: {
                                    display: false
                                },

                                tooltip: {
                                    backgroundColor: "#10234b",
                                    padding: 12,
                                    cornerRadius: 10
                                }
                            }
                        }
                    }
                );
            }

        } catch (error) {

            console.error("Erreur des graphiques :", error);

        }
    }

    initializeCharts();


    // ======================================
    // 7. CHANGEMENT DE PERIODE
    // ======================================

    const periodSelect =
        document.getElementById("periodSelect");

    if (periodSelect) {

        periodSelect.addEventListener("change", function () {

            if (this.value !== "month") {

                alert(
                    "Les données hebdomadaires et annuelles " +
                    "ne sont pas encore disponibles. " +
                    "La vue mensuelle affiche les données réelles."
                );

                this.value = "month";
                return;
            }

            if (appointmentsChart) {
                appointmentsChart.data.labels = moisLabels;
                appointmentsChart.data.datasets[0].data =
                    rendezVousParMois;

                appointmentsChart.update();
            }
        });
    }


    // ======================================
    // 8. RECHERCHE DES UTILISATEURS
    // ======================================

    const searchBtn =
        document.getElementById("searchBtn");

    function searchUsers() {

        const search = prompt(
            "Entrez le nom ou le rôle de l'utilisateur :"
        );

        if (search === null) return;

        const rows = document.querySelectorAll(
            "#usersTableBody tr"
        );

        rows.forEach(row => {

            const content = row.textContent.toLowerCase();

            row.style.display =
                content.includes(search.trim().toLowerCase())
                    ? ""
                    : "none";
        });
    }

    if (searchBtn) {
        searchBtn.addEventListener("click", searchUsers);
    }


    // ======================================
    // 9. FILTRER LES UTILISATEURS
    // ======================================

    const filterBtn =
        document.getElementById("filterBtn");

    if (filterBtn) {

        filterBtn.addEventListener("click", function () {

            const role = prompt(
                "Filtrer par rôle : médecin, patient, secrétaire ou admin.\n" +
                "Laissez vide pour afficher tout le monde."
            );

            if (role === null) return;

            const rows = document.querySelectorAll(
                "#usersTableBody tr"
            );

            rows.forEach(row => {

                const content = row.textContent.toLowerCase();

                row.style.display =
                    !role.trim() ||
                    content.includes(role.trim().toLowerCase())
                        ? ""
                        : "none";
            });
        });
    }


    // ======================================
    // 10. EXPORTER LES UTILISATEURS EN CSV
    // ======================================

    const exportBtn =
        document.getElementById("exportBtn");

    if (exportBtn) {

        exportBtn.addEventListener("click", function () {

            const table =
                document.getElementById("usersTable");

            if (!table) {
                alert("Tableau des utilisateurs introuvable.");
                return;
            }

            const rows = [...table.querySelectorAll("tr")];

            const csvContent = rows.map(row => {

                const cells = [...row.querySelectorAll("th, td")];

                return cells.map(cell => {

                    const value = cell.innerText
                        .trim()
                        .replace(/"/g, '""');

                    return `"${value}"`;

                }).join(";");

            }).join("\n");

            const blob = new Blob(
                ["\uFEFF" + csvContent],
                { type: "text/csv;charset=utf-8;" }
            );

            const url = URL.createObjectURL(blob);

            const link = document.createElement("a");

            link.href = url;
            link.download = "SmartClinic360_Utilisateurs.csv";

            document.body.appendChild(link);

            link.click();

            link.remove();

            URL.revokeObjectURL(url);
        });
    }


    // ======================================
    // 11. AJOUTER UN UTILISATEUR
    // ======================================

    const addUserBtn =
        document.getElementById("addUserBtn");

    if (addUserBtn) {

        addUserBtn.addEventListener("click", function () {

            alert(
                "Fonctionnalité d'ajout utilisateur.\n" +
                "Le formulaire sera connecté au backend Flask."
            );

        });
    }


    // ======================================
    // 12. SUPPORT
    // ======================================

    const supportBtn =
        document.getElementById("supportBtn");

    if (supportBtn) {

        supportBtn.addEventListener("click", function () {

            alert(
                "Bienvenue dans le support SmartClinic360 !"
            );

        });
    }


    // ======================================
    // 13. DISPOSITION COMPACTE
    // ======================================

    const layoutBtn =
        document.getElementById("layoutBtn");

    const adminPage =
        document.querySelector(".admin-page");

    if (layoutBtn && adminPage) {

        layoutBtn.addEventListener("click", function () {

            adminPage.classList.toggle("compact-layout");

        });
    }


    // ======================================
    // 14. ANIMATION AU SURVOL
    // ======================================

    const cards = document.querySelectorAll(
        ".stat-card, .panel"
    );

    cards.forEach(card => {

        card.addEventListener("mouseenter", function () {
            this.style.willChange = "transform";
        });

        card.addEventListener("mouseleave", function () {
            this.style.willChange = "auto";
        });

    });


    // ======================================
    // 15. BOUTON VOIR TOUT
    // ======================================

    const seeAll =
        document.querySelector(".see-all");

    if (seeAll) {

        seeAll.addEventListener("click", function (event) {

            event.preventDefault();

            alert(
                "La liste complète des utilisateurs sera disponible " +
                "dans la page Utilisateurs."
            );

        });
    }


    // ======================================
    // 16. INITIALISATION TERMINEE
    // ======================================

    console.log(
        "SmartClinic360 Admin Dashboard connecté aux données Flask !"
    );

});
