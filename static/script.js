// ---------------- FORM VALIDATION ----------------

function validateForm() {

    const phone =
        document.getElementById("phone").value;

    const quantity =
        document.getElementById("quantity").value;


    if (!/^[0-9]{10}$/.test(phone)) {

        alert(
            "Please enter a valid 10-digit mobile number."
        );

        return false;
    }


    if (quantity <= 0) {

        alert(
            "Food quantity must be greater than zero."
        );

        return false;
    }


    return true;
}


// ---------------- FOOD SEARCH ----------------

function searchFood() {

    const search =
        document
        .getElementById("searchBox")
        .value
        .toLowerCase();


    const cards =
        document.querySelectorAll(".food-card");


    cards.forEach(function(card) {

        const text =
            card.innerText.toLowerCase();


        if (text.includes(search)) {

            card.style.display = "block";

        } else {

            card.style.display = "none";

        }

    });
}


// ---------------- FRESHNESS TIMER ----------------

function updateTimers() {

    const timers =
        document.querySelectorAll(".timer");


    timers.forEach(function(timer) {

        const expiry =
            new Date(
                timer.dataset.expiry
            ).getTime();


        const now =
            new Date().getTime();


        const difference =
            expiry - now;


        if (difference <= 0) {

            timer.innerHTML =
                "⚠️ Expired";

            timer.style.color =
                "red";

            return;

        }


        const hours =
            Math.floor(
                difference /
                (1000 * 60 * 60)
            );


        const minutes =
            Math.floor(
                (difference %
                (1000 * 60 * 60)) /
                (1000 * 60)
            );


        timer.innerHTML =
            hours + "h " +
            minutes + "m remaining";

    });
}


updateTimers();

setInterval(
    updateTimers,
    60000
);