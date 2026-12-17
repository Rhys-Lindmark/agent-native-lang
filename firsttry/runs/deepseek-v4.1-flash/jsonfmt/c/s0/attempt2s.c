if (v->nmembers > 1) {
    typedef struct { JMember *m; size_t idx; } IdxM;
    IdxM *arr = malloc(v->nmembers * sizeof(IdxM));
    ...
    qsort(arr, ...);
    JMember *out = malloc(v->nmembers * sizeof(JMember));
    size_t no = 0;
    size_t i = 0;
    while (i < v->nmembers) {
        size_t j = i + 1;
        while (j < v->nmembers && key_eq(arr[i].m, arr[j].m)) j++;
        /* free all in group except last */
        for (size_t k = i; k < j - 1; k++) {
            free(arr[k].m->key); free(arr[k].m->key16); free_value(arr[k].m->val);
        }
        out[no++] = *arr[j-1].m;
        i = j;
    }
    free(v->members);
    v->members = out;
    v->nmembers = no;
    free(arr);
}
