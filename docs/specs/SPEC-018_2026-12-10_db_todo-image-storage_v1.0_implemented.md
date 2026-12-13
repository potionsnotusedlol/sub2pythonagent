# SPEC-018: Store an image with a task

- **ID:** SPEC-018
- **Created:** 2026-12-10
- **Area:** db
- **Version:** v1.0
- **Status:** implemented
- **Issue:** [#88](https://github.com/potionsnotusedlol/sub2pythonagent/issues/88)

## 1. Goal

Implement the ability to store an image in a task.

## 2. Requirements

1. A task can have an associated image.
2. The image is stored on disk.
3. The task stores the path to its image in a separate field.
4. The image path is associated with the corresponding task.
5. The application imposes no upload size limit in bytes.

The issue recommends storing the image file on disk and storing its path in the task record.

## 3. Acceptance criteria

- [ ] A task can be associated with an image.
- [ ] The image file is stored on disk.
- [ ] A separate task field stores the image path.
- [ ] The stored path identifies the image associated with that task.

## 4. Out of scope

- Adding image editing or image-processing features.
- Adding image galleries or image sharing.
- Adding unrelated task fields.

## 5. Details not specified by the Issue

The issue summary does not specify upload interface, supported image formats, file naming, or image display location. These must be clarified or proposed for review before implementation; this specification does not invent values for them.

## Changelog

| Version | Date       | Change         |
|---------|------------|----------------|
| v1.0    | 2026-12-10 | First version. |
