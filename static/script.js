document.addEventListener('DOMContentLoaded', () => {
    const inputField = document.getElementById('movie-input');
    const searchBtn = document.getElementById('search-btn');
    const loader = document.getElementById('loader');
    const errorMsg = document.getElementById('error-message');
    const resultsSection = document.getElementById('results-section');
    const grid = document.getElementById('recommendations-grid');
    const autocompleteList = document.getElementById('autocomplete-list');

    // Autocomplete Logic
    let debounceTimer;
    inputField.addEventListener('input', (e) => {
        clearTimeout(debounceTimer);
        const query = e.target.value;
        
        if (!query) {
            autocompleteList.innerHTML = '';
            return;
        }

        debounceTimer = setTimeout(() => {
            fetch(`/autocomplete?q=${encodeURIComponent(query)}`)
                .then(response => response.json())
                .then(data => {
                    autocompleteList.innerHTML = '';
                    data.forEach(item => {
                        const div = document.createElement('div');
                        div.textContent = item;
                        div.addEventListener('click', () => {
                            inputField.value = item;
                            autocompleteList.innerHTML = '';
                            getRecommendations(item);
                        });
                        autocompleteList.appendChild(div);
                    });
                });
        }, 300); // 300ms debounce
    });

    // Close autocomplete when clicking outside
    document.addEventListener('click', (e) => {
        if (e.target !== inputField && e.target !== autocompleteList) {
            autocompleteList.innerHTML = '';
        }
    });

    // Search trigger
    searchBtn.addEventListener('click', () => {
        const title = inputField.value.trim();
        if (title) {
            getRecommendations(title);
        }
    });

    inputField.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            const title = inputField.value.trim();
            if (title) {
                autocompleteList.innerHTML = '';
                getRecommendations(title);
            }
        }
    });

    function getRecommendations(title) {
        // Reset UI
        errorMsg.classList.add('hidden');
        resultsSection.classList.add('hidden');
        grid.innerHTML = '';
        loader.classList.remove('hidden');

        fetch('/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ title: title })
        })
        .then(response => response.json())
        .then(data => {
            loader.classList.add('hidden');
            
            if (data.error) {
                errorMsg.textContent = data.error;
                errorMsg.classList.remove('hidden');
            } else if (data.recommendations && data.recommendations.length > 0) {
                renderCards(data.recommendations);
                resultsSection.classList.remove('hidden');
                // Scroll to results smoothly
                setTimeout(() => {
                    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }, 100);
            }
        })
        .catch(err => {
            loader.classList.add('hidden');
            errorMsg.textContent = 'An error occurred while fetching recommendations. Please try again.';
            errorMsg.classList.remove('hidden');
            console.error(err);
        });
    }

    function renderCards(movies) {
        movies.forEach((movie, index) => {
            const card = document.createElement('div');
            card.className = 'card';
            
            // Format title to add ellipsis if too long, matching the image look
            let displayTitle = movie.title;
            if (displayTitle.length > 20) {
                displayTitle = displayTitle.substring(0, 18) + '...';
            }

            card.innerHTML = `
                <div class="card-icon">
                    <i class="fa-solid fa-film"></i>
                </div>
                <div class="card-info">
                    <div class="card-title">${displayTitle}</div>
                    <div class="card-rating">
                        <i class="fa-solid fa-star"></i> Trending
                    </div>
                </div>
            `;
            
            grid.appendChild(card);
        });
    }
});
