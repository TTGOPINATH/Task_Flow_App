function togglePassword(inputId, element){

    const input = document.getElementById(inputId);
    const icon = element.querySelector("img");

    if(input.type === "password"){

        input.type = "text";
        icon.src = "/static/view.png";

    }else{

        input.type = "password";
        icon.src = "/static/close-eye.png";

    }
}

