
import json
from collections import Counter
from pathlib import Path

from django.db import migrations
from django.core.management.color import no_style


def import_answers(apps, schema_editor):
    Answer = apps.get_model("quizzes", "Answer")
    Question = apps.get_model("quizzes", "Question")

    db_alias = schema_editor.connection.alias

    fixture_path = (
        Path(__file__).resolve().parent.parent
        / "fixtures"
        / "answers_only.json"
    )

    with open(fixture_path, "r", encoding="utf-8") as file:
        records = json.load(file)

    if len(records) != 13160:
        raise RuntimeError(
            f"Expected 13160 answers, found {len(records)}"
        )

    if Answer.objects.using(db_alias).exists():
        raise RuntimeError(
            "Answer table is not empty. Import cancelled."
        )

    answer_ids = []
    question_counts = Counter()
    correct_counts = Counter()
    answer_objects = []

    for record in records:
        if record.get("model") != "quizzes.answer":
            raise RuntimeError("Unexpected model in fixture.")

        pk = record["pk"]
        fields = record["fields"]

        question_id = fields["question"]

        answer_ids.append(pk)
        question_counts[question_id] += 1

        if fields["is_correct"]:
            correct_counts[question_id] += 1

        answer_objects.append(
            Answer(
                pk=pk,
                question_id=question_id,
                answer_text=fields["answer_text"],
                answer_text_en=fields["answer_text_en"],
                is_correct=fields["is_correct"],
            )
        )

    if len(set(answer_ids)) != 13160:
        raise RuntimeError("Duplicate answer IDs found.")

    if len(question_counts) != 3290:
        raise RuntimeError("Unexpected question count.")

    if any(count != 4 for count in question_counts.values()):
        raise RuntimeError("Some questions do not have 4 answers.")

    if any(correct_counts[qid] != 1 for qid in question_counts):
        raise RuntimeError(
            "Every question must have exactly one correct answer."
        )

    existing_question_ids = set(
        Question.objects.using(db_alias)
        .filter(pk__in=question_counts.keys())
        .values_list("pk", flat=True)
    )

    missing_ids = set(question_counts.keys()) - existing_question_ids

    if missing_ids:
        raise RuntimeError(
            f"Missing question IDs: {sorted(missing_ids)[:10]}"
        )

    Answer.objects.using(db_alias).bulk_create(
        answer_objects,
        batch_size=500,
    )

    statements = schema_editor.connection.ops.sequence_reset_sql(
        no_style(),
        [Answer],
    )

    with schema_editor.connection.cursor() as cursor:
        for statement in statements:
            cursor.execute(statement)


class Migration(migrations.Migration):

    dependencies = [
        (
            "quizzes",
            "0003_alter_question_order",
        ),
    ]

    operations = [
        migrations.RunPython(
            import_answers,
            migrations.RunPython.noop,
        ),
    ]
