;;; emacs.el --- Minimal project-local Org entry for PIM -*- lexical-binding: t; -*-

;;; Code:

(defvar org-directory)
(defvar org-default-notes-file)
(defvar org-agenda-files)
(defvar org-archive-location)
(defvar reading-leader-map)

(defvar pim-root
  (file-name-as-directory (expand-file-name (or (getenv "PIM_ROOT") "~/Nexus/PIM")))
  "Root directory of the PIM repository.")

(setq org-directory (directory-file-name pim-root)
      org-default-notes-file (expand-file-name "tasks/inbox.org" pim-root)
      org-agenda-files (list (expand-file-name "tasks/inbox.org" pim-root)
                             (expand-file-name "tasks/tasks.org" pim-root))
      org-archive-location (expand-file-name
                            (format "tasks/archive/%s.org::datetree/"
                                    (format-time-string "%Y"))
                            pim-root))

(defun pim-open-tasks ()
  "Open `tasks/tasks.org'."
  (interactive)
  (find-file (expand-file-name "tasks/tasks.org" pim-root)))

(defun pim-open-today-journal ()
  "Open today's daily journal (`journal/YYYY/MM/YYYY-MM-DD.org', 06:00 day reset)."
  (interactive)
  (let* ((now (current-time))
         (hour (nth 2 (decode-time now)))
         (day-time (if (< hour 6) (time-subtract now (seconds-to-time 86400)) now))
         (weekdays ["Sun" "Mon" "Tue" "Wed" "Thu" "Fri" "Sat"])
         (wd (aref weekdays (nth 6 (decode-time day-time))))
         (y (format-time-string "%Y" day-time))
         (m (format-time-string "%m" day-time))
         (d (format-time-string "%Y-%m-%d" day-time))
         (file (expand-file-name (format "journal/%s/%s/%s.org" y m d) pim-root))
         (dir (file-name-directory file)))
    (unless (file-directory-p dir)
      (make-directory dir t))
    (find-file file)
    (when (= (buffer-size) 0)
      (insert (format "#+title: %s %s\n\n* 发生了什么\n\n* 心中想的是什么\n\n" d wd)))))

(when (boundp 'reading-leader-map)
  (define-key reading-leader-map (kbd "n j") #'pim-open-today-journal)
  (define-key reading-leader-map (kbd "n p") #'pim-open-tasks))

(provide 'pim-project-editor)
;;; emacs.el ends here
