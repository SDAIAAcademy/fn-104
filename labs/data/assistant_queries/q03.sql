-- Question: how many delivery attempts were not refused (delivered attempts included)?
SELECT count(*) AS attempts
FROM delivery_attempts
WHERE failure_reason <> 'refused';
