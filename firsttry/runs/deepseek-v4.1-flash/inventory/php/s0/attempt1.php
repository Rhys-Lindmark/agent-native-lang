<?php

$stock = [];        // sku => total units in stock (including held)
$orders = [];       // order id => ['sku' => ..., 'qty' => ..., 'state' => 'reserved'|'shipped'|'cancelled']
$usedOrderIds = []; // order id => true (ever used)

function is_valid_qty(string $q): bool {
    return preg_match('/^[1-9][0-9]*$/', $q) === 1;
}

while (($line = fgets(STDIN)) !== false) {
    $line = rtrim($line, "\r\n");
    if (trim($line) === '') {
        continue;
    }
    $tokens = preg_split('/\s+/', trim($line));
    $cmd = $tokens[0];
    $n = count($tokens);

    if ($cmd === 'ADD') {
        if ($n !== 3) { echo "ERR bad command\n"; continue; }
        $sku = $tokens[1];
        $q = $tokens[2];
        if (!is_valid_qty($q)) { echo "ERR qty\n"; continue; }
        if (!isset($stock[$sku])) $stock[$sku] = 0;
        $stock[$sku] += (int)$q;
        echo "OK\n";
    } elseif ($cmd === 'RESERVE') {
        if ($n !== 4) { echo "ERR bad command\n"; continue; }
        $order = $tokens[1];
        $sku = $tokens[2];
        $q = $tokens[3];
        if (isset($usedOrderIds[$order])) { echo "ERR order exists\n"; continue; }
        if (!is_valid_qty($q)) { echo "ERR qty\n"; continue; }
        if (!isset($stock[$sku])) { echo "ERR unknown sku\n"; continue; }
        // compute available
        $held = 0;
        foreach ($orders as $o) {
            if ($o['state'] === 'reserved' && $o['sku'] === $sku) $held += $o['qty'];
        }
        $available = $stock[$sku] - $held;
        if ((int)$q > $available) { echo "ERR insufficient\n"; continue; }
        $orders[$order] = ['sku' => $sku, 'qty' => (int)$q, 'state' => 'reserved'];
        $usedOrderIds[$order] = true;
        echo "OK\n";
    } elseif ($cmd === 'SHIP') {
        if ($n !== 2) { echo "ERR bad command\n"; continue; }
        $order = $tokens[1];
        if (!isset($orders[$order])) { echo "ERR unknown order\n"; continue; }
        if ($orders[$order]['state'] !== 'reserved') { echo "ERR not reserved\n"; continue; }
        $stock[$orders[$order]['sku']] -= $orders[$order]['qty'];
        $orders[$order]['state'] = 'shipped';
        echo "OK\n";
    } elseif ($cmd === 'CANCEL') {
        if ($n !== 2) { echo "ERR bad command\n"; continue; }
        $order = $tokens[1];
        if (!isset($orders[$order])) { echo "ERR unknown order\n"; continue; }
        if ($orders[$order]['state'] !== 'reserved') { echo "ERR not reserved\n"; continue; }
        $orders[$order]['state'] = 'cancelled';
        echo "OK\n";
    } elseif ($cmd === 'STOCK') {
        if ($n !== 2) { echo "ERR bad command\n"; continue; }
        $sku = $tokens[1];
        if (!isset($stock[$sku])) { echo "ERR unknown sku\n"; continue; }
        $held = 0;
        foreach ($orders as $o) {
            if ($o['state'] === 'reserved' && $o['sku'] === $sku) $held += $o['qty'];
        }
        $available = $stock[$sku] - $held;
        echo "$available $held\n";
    } else {
        echo "ERR bad command\n";
    }
}

exit(0);
