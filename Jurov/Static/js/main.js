// Пока пустой, можно добавить функционал позже
console.log('Система загружена');

// Проверка авторизации
function getToken() {
    return localStorage.getItem('token');
}

function isAuthenticated() {
    return !!getToken();
}