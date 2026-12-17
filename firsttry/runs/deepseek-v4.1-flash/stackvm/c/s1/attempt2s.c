case OP_JZ: {
    if (vtop < 1) { report_error("ERR stack underflow"); goto exec_done; }
    vtop--;
    int z = bi_is_zero(&vstack[vtop]);
    bi_free(&vstack[vtop]);
    bi_init(&vstack[vtop]);
    if (z) next = ins->target;
    break;
}
