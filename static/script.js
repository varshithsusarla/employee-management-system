document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("searchInput");
    const departmentFilter = document.getElementById("departmentFilter");
    const rows = document.querySelectorAll("table tbody tr");

    function filterEmployees() {
        const searchText = searchInput.value.toLowerCase();
        const selectedDepartment = departmentFilter.value.toLowerCase();

        rows.forEach(function (row) {
            const rowText = row.textContent.toLowerCase();
            const department = row.cells[3].textContent.trim().toLowerCase();

            const matchesSearch = rowText.includes(searchText);
            const matchesDepartment =
                selectedDepartment === "" ||
                department === selectedDepartment;

            row.style.display =
                matchesSearch && matchesDepartment ? "" : "none";
        });
    }

    searchInput.addEventListener("input", filterEmployees);
    departmentFilter.addEventListener("change", filterEmployees);

});