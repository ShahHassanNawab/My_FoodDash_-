<?php

include "db.php";

if ($_SERVER["REQUEST_METHOD"] == "POST") {

    $name = $_POST['name'];
    $food = $_POST['food'];
    $address = $_POST['address'];

    $sql = "INSERT INTO orders (name, food, address)
            VALUES ('$name', '$food', '$address')";

    if ($conn->query($sql) === TRUE) {
        echo "Order Placed Successfully";
    } else {
        echo "Error: " . $conn->error;
    }

}

?>