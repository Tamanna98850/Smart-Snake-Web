function startGame() {

    const input =
        document.getElementById(
            "playerNameInput"
        );


    const name =
        input.value.trim();


    if (name === "") {

        alert(
            "Please enter your player name."
        );

        input.focus();

        return;
    }


    localStorage.setItem(
        "smartSnakePlayerName",
        name
    );


    window.location.href =
        "/game";
}


document.addEventListener(
    "DOMContentLoaded",
    function () {

        const input =
            document.getElementById(
                "playerNameInput"
            );


        input.focus();


        input.addEventListener(
            "keydown",
            function (event) {

                if (
                    event.key === "Enter"
                ) {

                    startGame();

                }

            }
        );

    }
);