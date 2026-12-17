
const navigation = document.getElementById("navigation");

const indicator = document.getElementById("indicator");

const buttons = Array.from(
    document.querySelectorAll(".nav-button")
);

let currentPage = "Início";
let initialized = false;


/* Comunicação com o Streamlit */

function sendMessage(type, data = {}) {

    window.parent.postMessage(
        {
            isStreamlitMessage: true,
            type: type,
            ...data
        },
        "*"
    );

}


function setComponentValue(value) {

    sendMessage(
        "streamlit:setComponentValue",
        {
            value: value,
            dataType: "json"
        }
    );

}


function updateFrameHeight() {

    sendMessage(
        "streamlit:setFrameHeight",
        {
            height: navigation.offsetHeight + 4
        }
    );

}


/* Movimento do destaque */

function moveIndicator(page, animate = true) {

    const button = buttons.find(
        item => item.dataset.page === page
    );

    if (!button) {
        return;
    }

    if (!animate) {
        indicator.style.transition = "none";
    }

    indicator.style.width =
        button.offsetWidth + "px";

    indicator.style.height =
        button.offsetHeight + "px";

    indicator.style.transform =
        `translateX(${button.offsetLeft}px)`;

    if (!animate) {

        void indicator.offsetWidth;

        indicator.style.transition = "";

    }

}


/* Atualização visual dos botões */

function updateButtons(page) {

    buttons.forEach(button => {

        const active = button.dataset.page === page;

        button.classList.toggle(
            "active",
            active
        );

        button.setAttribute(
            "aria-pressed",
            String(active)
        );

    });

}


/* Seleção de página */

function selectPage(
    page,
    notifyPython = true,
    animate = true
) {

    const validPage = buttons.some(
        button => button.dataset.page === page
    );

    if (!validPage) {
        return;
    }

    const changed = currentPage !== page;

    currentPage = page;

    moveIndicator(
        page,
        animate
    );

    updateButtons(page);

    if (notifyPython && changed) {

        setComponentValue(page);

    }

}


/* Eventos dos botões */

buttons.forEach(button => {

    button.addEventListener(
        "click",
        () => {

            selectPage(
                button.dataset.page,
                true,
                true
            );

        }
    );

});


/* Recebe informações do Python */

window.addEventListener(
    "message",
    event => {

        if (event.source !== window.parent) {
            return;
        }

        const message = event.data;

        if (!message ||
            message.type !== "streamlit:render") {

            return;

        }

        const args = message.args || {};

        const page = args.pagina || "Início";

        if (!initialized) {

            selectPage(
                page,
                false,
                false
            );

            initialized = true;

        } else if (page !== currentPage) {

            selectPage(
                page,
                false,
                true
            );

        }

        updateFrameHeight();

    }
);


/* Ajuste automático do tamanho */

const resizeObserver = new ResizeObserver(() => {

    moveIndicator(
        currentPage,
        false
    );

    updateFrameHeight();

});

resizeObserver.observe(navigation);


/* Inicialização */

selectPage(
    "Início",
    false,
    false
);

sendMessage(
    "streamlit:componentReady",
    {
        apiVersion: 1
    }
);

updateFrameHeight();
