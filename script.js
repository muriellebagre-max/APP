document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.querySelector(".search-bar input");
    const searchButton = document.querySelector(".search-bar button");
    const itemCards = document.querySelectorAll(".item-card");

    const handleSearch = () => {
        const query = searchInput.value.toLowerCase().trim();
        
        itemCards.forEach(card => {
            const title = card.querySelector("h3").textContent.toLowerCase();
            if (title.includes(query)) {
                card.style.display = "block";
            } else {
                card.style.display = "none";
            }
        });
    };

    searchButton.addEventListener("click", handleSearch);
    searchInput.addEventListener("keyup", (e) => {
        if (e.key === "Enter") {
            handleSearch();
        }
    });

    const cartButtons = document.querySelectorAll(".btn-cart, .btn-sm");
    const cartCountElement = document.querySelector(".cart-count");

    cartButtons.forEach(button => {
        button.addEventListener("click", (e) => {
            e.preventDefault();
            
            let currentCount = parseInt(cartCountElement.textContent) || 0;
            cartCountElement.textContent = currentCount + 1;
            
            button.style.backgroundColor = "#005f50";
            button.innerHTML = '<i class="fas fa-check"></i>';
            button.disabled = true;
        });
    });
});