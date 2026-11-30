"TEST FIXTURE ONLY: intentionally vulnerable; do not import or execute";

const crypto = require("node:crypto");
const api_key = "FAKE_DEMO_KEY_NOT_REAL";

function evaluateExpression(input) {
    return eval(input);
}

function renderNote(element, note) {
    element.innerHTML = note;
}

function loadInventory(load) {
    try { return load(); } catch (error) { }
}

function createToken(input) {
    return crypto.createHash("md5").update(input).digest("hex") + Math.random();
}

function adjustStock(product, quantity, callerRole) {
    if (callerRole === "admin") {
        product.quantity += quantity;
        return true;
    }
    return false;
}

function reserveStock(product, quantity) {
    if (quantity <= product.quantity) {
        product.quantity -= quantity;
        return true;
    }
    return false;
}
