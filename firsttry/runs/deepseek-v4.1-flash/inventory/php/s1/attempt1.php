<?php

$stock = [];      // sku => total units added
$reserved = [];   // sku => units held by reserved orders
$orders = [];     // order => ['sku'=>..., 'qty'=>..., 'status'=>'reserved'|'shipped'|'cancelled']

function isPositiveQty(string $s): bool {
    return preg_match('/^[1-9][0-9]*$/', $s) === 1;
}

while (($line = fgets(STDIN)) !== false) {
    $line = rtrim($line, "\r\n");
    if (trim($line) === '') continue;
    $tokens = preg_split('/ +/', trim($line));
    $cmd = $tokens[0];
    $n = count($tokens);

    switch ($cmd) {
        case 'ADD':
            if ($n !== 3) { echo "ERR bad command\n"; break; }
            $sku = $tokens[1]; $q = $tokens[2];
            if (!isPositiveQty($q)) { echo "ERR qty\n"; break; }
            if (!isset($stock[$sku])) { $stock[$sku] = 0; $reserved[$sku] = 0; }
            $stock[$sku] += (int)$q;
            echo "OK\n";
            break;

        case 'RESERVE':
            if ($n !== 4) { echo "ERR bad command\n"; break; }
            $order = $tokens[1]; $sku = $tokens[2]; $q = $tokens[3];
            if (isset($orders[$order])) { echo "ERR order exists\n"; break; }
            if (!isPositiveQty($q)) { echo "ERR qty\n"; break; }
            if (!isset($stock[$sku])) { echo "ERR unknown sku\n"; break; }
            $available = $stock[$sku] - $reserved[$sku];
            if ((int)$q > $available) { echo "ERR insufficient\n"; break; }
            $orders[$order] = ['sku' => $sku, 'qty' => (int)$q, 'status' => 'reserved'];
            $reserved[$sku] += (int)$q;
            echo "OK\n";
            break;

        case 'SHIP':
            if ($n !== 2) { echo "ERR bad command\n"; break; }
            $order = $tokens[1];
            if (!isset($orders[$order])) { echo "ERR unknown order\n"; break; }
            if ($orders[$order]['status'] !== 'reserved') { echo "ERR not reserved\n"; break; }
            $sku = $orders[$order]['sku'];
            $q = $orders[$order]['qty'];
            $stock[$sku] -= $q;
            $reserved[$sku] -= $q;
            $orders[$order]['status'] = 'shipped';
            echo "OK\n";
            break;

        case 'CANCEL':
            if ($n !== 2) { echo "ERR bad command\n"; break; }
            $order = $tokens[1];
            if (!isset($orders[$order])) { echo "ERR unknown order\n"; break; }
            if ($orders[$order]['status'] !== 'reserved') { echo "ERR not reserved\n"; break; }
            $sku = $orders[$order]['sku'];
            $q = $orders[$order]['qty'];
            $reserved[$sku] -= $q;
            $orders[$order]['status'] = 'cancelled';
            echo "OK\n";
            break;

        case 'STOCK':
            if ($n !== 2) { echo "ERR bad command\n"; break; }
            $sku = $tokens[1];
            if (!isset($stock[$sku])) { echo "ERR unknown sku\n"; break; }
            $a = $stock[$sku] - $reserved[$sku];
            $r = $reserved[$sku];
            echo "$a $r\n";
            break;

        default:
            echo "ERR bad command\n";
    }
}

exit(0);
