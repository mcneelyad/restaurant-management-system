document.addEventListener("DOMContentLoaded", () => {
    const menuItemFormMessage = document.querySelector("#menu_item_form_message");
    const categoryNames = document.querySelectorAll(".category-name");

    const searchInput = document.getElementById("search_input");

    const filterCategory = document.getElementById("filter_category");
    const debounceTimeout = 300; // Delay in milliseconds

    const editBtns = document.querySelectorAll(".btn-edit");
    const editSaveBtns = document.querySelectorAll(".btn-edit-save");

    const editSubtitleBtns = document.querySelectorAll(".btn-edit-subtitle");

    const deleteBtns = document.querySelectorAll(".btn-delete");

    let debounceTimer;

    // Toggle category content visibility
    categoryNames.forEach((categoryName) => {
        categoryName.addEventListener("click", () => {
            const categorySection = categoryName.parentElement;
            const categoryContent = categorySection.querySelector(".category-content");

            // Toggle expanded class and content visibility
            categorySection.classList.toggle("expanded");
            categoryContent.style.display = categoryContent.style.display === "block" ? "none" : "block";

            // Toggle collapse icons
            const chevronRight = categoryName.querySelector(".fa-chevron-right");
            const chevronDown = categoryName.querySelector(".fa-chevron-down");
            chevronRight.style.display = chevronRight.style.display === "none" ? "inline" : "none";
            chevronDown.style.display = chevronDown.style.display === "none" ? "inline" : "none";
        });
    });

    // Toggle between "Add Menu Item" and "Add Category" forms
    document.getElementById("toggle_add_item_form").addEventListener("click", () => {
        toggleFormVisibility("add_item_form", "add_category_form", "toggle_add_item_form", "toggle_add_category_form");
    });

    document.getElementById("toggle_add_category_form").addEventListener("click", () => {
        toggleFormVisibility("add_category_form", "add_item_form", "toggle_add_category_form", "toggle_add_item_form");
    });

    // Handle "Add Menu Item" form submission
    document.getElementById("add_item_form").addEventListener("submit", (event) => {
        handleFormSubmission(event, menuItemFormMessage);
    });

    // Handle "Add Category" form submission
    document.getElementById("add_category_form").addEventListener("submit", (event) => {
        handleFormSubmission(event, menuItemFormMessage);
    });

    // Search input with debounce
    searchInput.addEventListener("input", () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            const searchTerm = searchInput.value.toLowerCase().trim();
            filterMenuItems(searchTerm);
        }, debounceTimeout);
    });

    // Filter dropdown functionality
    filterCategory.addEventListener("change", () => {
        const selectedCategoryId = filterCategory.value;
        filterByCategory(selectedCategoryId);
    });

    /**
     * Toggles the visibility of forms and updates active button styles.
     */
    function toggleFormVisibility(showFormId, hideFormId, activeButtonId, inactiveButtonId) {
        menuItemFormMessage.style.display = "none"; // Hide any existing messages
        document.getElementById(showFormId).style.display = "block";
        document.getElementById(hideFormId).style.display = "none";
        document.getElementById(activeButtonId).classList.add("active");
        document.getElementById(inactiveButtonId).classList.remove("active");
    }

    /**
     * Handles form submission via AJAX and displays success or error messages.
     */
    function handleFormSubmission(event, messageElement) {
        event.preventDefault(); // Prevent default form submission

        const form = event.target;
        const formData = new FormData(form);
        const url = form.action;

        fetch(url, {
            method: "POST",
            body: formData,
        })
            .then((response) => response.json())
            .then((data) => {
                if (data.message === "success") {
                    // close the modal and refresh the page
                    const modal = form.closest(".modal");
                    const modalInstance = bootstrap.Modal.getInstance(modal);
                    if (modalInstance) {
                        modalInstance.hide();
                    }
                    window.location.reload();
                } else {
                    messageElement.innerHTML = `<div class="alert alert-danger">${data.error || "An error occurred"}</div>`;
                }
                messageElement.style.display = "block";
            })
            .catch((error) => {
                console.error("Fetch error:", error);
                messageElement.innerHTML = `<div class="alert alert-danger">An unexpected error occurred</div>`;
                messageElement.style.display = "block";
            });
    }

    /**
     * Filters menu items based on the search term.
     */
    function filterMenuItems(searchTerm) {
        const categorySections = document.querySelectorAll(".category-section");

        categorySections.forEach((section) => {
            const categoryContent = section.querySelector(".category-content");
            const rows = categoryContent.querySelectorAll("tr[data-id]");
            let hasVisibleItems = false;

            rows.forEach((row) => {
                const itemName = row.querySelector("td:first-child").textContent.toLowerCase();
                if (itemName.includes(searchTerm)) {
                    row.style.display = ""; // Show row
                    hasVisibleItems = true;
                } else {
                    row.style.display = "none"; // Hide row
                }
            });

            // Show or hide the entire category based on whether it has visible items
            section.style.display = hasVisibleItems || searchTerm === "" ? "" : "none";
        });

        // Reset view if search term is empty
        if (searchTerm === "") {
            resetMenuItems();
        }
    }

    /**
     * Filters categories based on the selected category ID.
     */
    function filterByCategory(categoryId) {
        const categorySections = document.querySelectorAll(".category-section");

        categorySections.forEach((section) => {
            const sectionCategoryId = section.querySelector(".category-name").dataset.id;

            if (categoryId === "" || sectionCategoryId === categoryId) {
                section.style.display = ""; // Show matching or all categories
            } else {
                section.style.display = "none"; // Hide non-matching categories
            }
        });
    }

    /**
     * Resets the menu items to their original state.
     */
    function resetMenuItems() {
        const categorySections = document.querySelectorAll(".category-section");

        categorySections.forEach((section) => {
            section.style.display = ""; // Show all categories
            const rows = section.querySelectorAll("tr[data-id]");
            rows.forEach((row) => {
                row.style.display = ""; // Show all rows
            });
        });
    }

    // Edit and delete buttons functionality
    editBtns.forEach((btn) => {
        const editItemModal = document.getElementById("btn_edit_item_modal");
        btn.addEventListener("click", (evt) => {
            evt.preventDefault();

            // show the details of the menu item in a modal
            const menuItemId = evt.target.parentElement.parentElement.dataset.id;
            const url = `/menu/${menuItemId}`;

            fetch(url)
                .then((response) => response.json())
                .then((data) => {
                    const editForm = editItemModal.querySelector("#edit_item_form");
                    editForm.action = `/menu/${menuItemId}`;
                    editForm.method = "PUT";
                    
                    // populate the form with the menu item details
                    const editIdInput = editForm.querySelector("input[id='item_id']");
                    const itemNameInput = editForm.querySelector("input[id='item_name']");
                    const itemPriceInput = editForm.querySelector("input[id='item_price']");
                    const itemDescriptionInput = editForm.querySelector("textarea[id='item_description']");
                    const itemCategorySelect = editForm.querySelector("select[id='item_category']");
                    const itemAvailableInput = editForm.querySelector("input[id='item_available']");

                    const itemCategoryId = data.item.category.id;
                    const itemDetails = data.item;

                    editIdInput.value = menuItemId;
                    itemNameInput.value = itemDetails.name;
                    itemPriceInput.value = itemDetails.price;
                    itemDescriptionInput.value = itemDetails.description;
                    itemCategorySelect.value = itemCategoryId;
                    itemCategorySelect.querySelector(`option[value="${itemCategoryId}"]`).selected = true;
                    itemAvailableInput.checked = itemDetails.is_available;
                })
                .catch((error) => {
                    console.error("Fetch error:", error);
                });            
        });
    });

    editSaveBtns.forEach((btn) => {
        btn.addEventListener("click", (evt) => {
            evt.preventDefault();

            const editItemModal = document.getElementById("btn_edit_item_modal");
            const editForm = editItemModal.querySelector("#edit_item_form");

            // get the id from the item_id input
            const itemIdInput = editForm.querySelector("input[id='item_id']");
            const itemId = itemIdInput.value;

            if (!itemId) {
                menuItemFormMessage.innerHTML = `<div class="alert alert-danger">Item ID is missing</div>`;
                menuItemFormMessage.style.display = "block";
                return;
            }

            editForm.url = `/menu/${itemId}/`;
            editForm.method = "PUT";

            fetch(editForm.url, {
                method: "PUT",
                headers: {
                    "X-CSRFToken": document.querySelector('input[name="csrfmiddlewaretoken"]').value,
                },
                body: JSON.stringify({
                    "id": itemId,
                    "name": editForm.elements["item_name"].value,
                    "price": editForm.elements["item_price"].value,
                    "description": editForm.elements["item_description"].value,
                    "category": editForm.elements["item_category"].value,
                    "is_available": editForm.elements["item_available"].checked,
                    "csrfmiddlewaretoken": document.querySelector('input[name="csrfmiddlewaretoken"]').value,
                }),
            })
                .then((response) => response.json())
                .then((data) => {
                    if (data.message === "success") {
                        // close the modal and refresh the page
                        const modal = editItemModal.closest(".modal");
                        const modalInstance = bootstrap.Modal.getInstance(modal);
                        if (modalInstance) {
                            modalInstance.hide();
                        }
                        window.location.reload();
                    } else {
                        menuItemFormMessage.innerHTML = `<div class="alert alert-danger">${data.error || "An error occurred"}</div>`;
                    }
                    menuItemFormMessage.style.display = "block";
                })
                .catch((error) => {
                    console.error("Fetch error:", error);
                    menuItemFormMessage.innerHTML = `<div class="alert alert-danger">An unexpected error occurred</div>`;
                    menuItemFormMessage.style.display = "block";
                });
        });
    });

    deleteBtns.forEach((btn) => {
        btn.addEventListener("click", (evt) => {
            evt.preventDefault();

            if (!confirm("Are you sure you want to delete this item?")) {
                return;
            }

            const menuItemId = evt.target.parentElement.parentElement.dataset.id;
            const url = `/menu/${menuItemId}/`;

            fetch(url, {
                method: "DELETE",
                headers: {
                    "X-CSRFToken": document.querySelector('input[name="csrfmiddlewaretoken"]').value,
                },
            })
                .then((response) => response.json())
                .then((data) => {
                    if (data.message === "success") {
                        window.location.reload();
                    } else {
                        menuItemFormMessage.innerHTML = `<div class="alert alert-danger">${data.error || "An error occurred"}</div>`;
                    }
                    menuItemFormMessage.style.display = "block";
                })
                .catch((error) => {
                    console.error("Fetch error:", error);
                    menuItemFormMessage.innerHTML = `<div class="alert alert-danger">An unexpected error occurred</div>`;
                    menuItemFormMessage.style.display = "block";
                });
        });
    });

    editSubtitleBtns.forEach((btn) => {
        btn.addEventListener("click", (evt) => {
            evt.preventDefault();

            const categoryId = evt.target.dataset.id;
            const url = `/menu/category/${categoryId}/`;

            fetch(url)
                .then((response) => response.json())
                .then((data) => {
                    const editForm = document.getElementById("edit_category_form");
                    editForm.action = `/menu/category/${categoryId}/`;
                    editForm.method = "PUT";

                    // populate the form with the category details
                    const editIdInput = editForm.querySelector("input[id='category_id']");
                    const categoryNameInput = editForm.querySelector("input[id='category_name']");

                    const categoryDetails = data.category;

                    editIdInput.value = categoryId;
                    categoryNameInput.value = categoryDetails.name;
                })
                .catch((error) => {
                    console.error("Fetch error:", error);
                });
        });
    });
});