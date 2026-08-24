async function loadAnalytics() {

    try {

        const response =
            await fetch(
                "/api/analytics"
            );


        if (!response.ok) {

            throw new Error(
                "Analytics API error"
            );

        }


        const data =
            await response.json();


        document.getElementById(
            "totalGames"
        ).innerText =
            data.total_games;


        document.getElementById(
            "highestScore"
        ).innerText =
            data.highest_score;


        document.getElementById(
            "averageScore"
        ).innerText =
            data.average_score;


        document.getElementById(
            "highestLevel"
        ).innerText =
            data.highest_level;


        document.getElementById(
            "averageCombo"
        ).innerText =
            data.average_combo;


    } catch (error) {

        console.error(
            error
        );

    }

}


document.addEventListener(
    "DOMContentLoaded",
    loadAnalytics
);