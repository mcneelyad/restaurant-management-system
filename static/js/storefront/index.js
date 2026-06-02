const infoForm = document.querySelector('#restaurant_info_form');
const infoSubmit = document.querySelector('#restaurant_info_submit');
const infoFormInputs = document.querySelectorAll('.form-control');

const addImageBtn = document.getElementById('add_image_btn');
const imageUploadInput = document.getElementById('image_upload_input');

const deleteImageBtns = document.querySelectorAll('.delete-image-btn');

deleteImageBtns.forEach(btn => {
    btn.addEventListener('click', async function() {
        if (!confirm('Are you sure you want to delete this image?')) {
            return;
        }
        const imageId = btn.dataset.imageId;
        const restaurantId = btn.dataset.restaurantId;

        try {
            const response = await fetch(`/profile/delete/${restaurantId}`, {
                method: 'DELETE',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                },
                body: JSON.stringify({ imageId }),
            });

            if (response.ok) {
                const data = await response.json();
                alert(data.message);

                window.location.reload();
            } else {
                console.error('Failed to delete image');
                alert('Failed to delete image');
            }
        } catch (error) {
            console.error('Error deleting image:', error);
        }
    });
});

addImageBtn.addEventListener('click', function() {
    imageUploadInput.click();
});

imageUploadInput.addEventListener('change', async function(event) {
    // get restaurant id from the hidden input dataset attribute
    const resturantId = imageUploadInput.dataset.restaurantId;
    const file = event.target.files[0];
    if (file) {
        console.log(file)
        const formData = new FormData();
        formData.append('image', file);

        try {
            const response = await fetch(`/profile/upload/${resturantId}`, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                },
                body: formData,
            });

            if (response.ok) {
                const data = await response.json();
                alert(data.message);

                window.location.reload();

            } else {
                console.error('Failed to upload image');
                alert('Failed to upload image');
            }
        } catch (error) {
            console.error('Error uploading image:', error);
        }
    }
});

const daysOfTheWeekArray = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];

daysOfTheWeekArray.forEach(day => {
    const toggle = document.querySelector(`#${day}_hours_toggle`);
    const openingInput = document.querySelector(`#${day}_hours_open`);
    const closingInput = document.querySelector(`#${day}_hours_close`);

    toggle.addEventListener('click', () => {
        const isDisabled = !toggle.checked;
        openingInput.disabled = isDisabled;
        closingInput.disabled = isDisabled;

        if (isDisabled) {
            openingInput.value = '';
            closingInput.value = '';
        }
    });

    // Initialize the inputs based on the toggle state
    const isDisabled = !toggle.checked;
    openingInput.disabled = isDisabled;
    closingInput.disabled = isDisabled;
});

infoSubmit.addEventListener('click', async (e) => {
    e.preventDefault();
    let formData = new FormData(infoForm);
    let reqData = Object.fromEntries(formData);

    reqData["business_hours"] = {};
    daysOfTheWeekArray.forEach(day => {
        reqData["business_hours"][day] = {};
    });

    // Remove days of the week from the form data for better organization
    for (let i = 0; i < infoFormInputs.length; i++) {
        let daysOfTheWeekInputName = infoFormInputs[i].name.split("_")[0];
        if (daysOfTheWeekArray.includes(daysOfTheWeekInputName)) {
            reqData["business_hours"][daysOfTheWeekInputName][infoFormInputs[i].name] = infoFormInputs[i].value;
            delete reqData[infoFormInputs[i].name];
        }
    }

    const response = await fetch('/profile/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken'),
        },
        body: JSON.stringify(reqData),
    });
    if (response.ok) {
        console.log('Restaurant info updated');
        alert('Restaurant info successfully updated');
    } else {
        console.error('Failed to update restaurant info');
    }
});