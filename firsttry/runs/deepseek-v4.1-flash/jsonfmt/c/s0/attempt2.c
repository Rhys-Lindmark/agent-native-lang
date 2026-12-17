size_t out = 0;
size_t i = 0;
JMember *newm = malloc(v->nmembers * sizeof(JMember)); // at most nmembers
while (i < v->nmembers) {
    size_t j = i + 1;
    while (j < v->nmembers && keyeq(&v->members[ord[i]], &v->members[ord[j]])) j++;
    size_t keep = ord[j-1];
    /* free others */
    for (size_t k = i; k < j; k++) {
        if (ord[k] == keep) continue;
        free(v->members[ord[k]].key);
        free(v->members[ord[k]].key16);
        free_value(v->members[ord[k]].val);
    }
    newm[out++] = v->members[keep];
    i = j;
}
free(v->members);
v->members = newm;
v->nmembers = out;
