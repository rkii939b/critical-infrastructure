from pathlib import Path
import pandas as pd
from app import create_app
from app.extensions import db
from app.models import RawDatasetFile, TepRun, SensorVariable, SensorObservation, VariableStatistic
from app.services.tep_loader import load_rdata_file, derive_dataset_role
from app.services.tep_preprocessor import normalize_tep_dataframe, select_variable_columns
from app.services.threshold_builder import derive_thresholds

DATA_DIR = Path('Data')


def ingest():
    app = create_app()
    with app.app_context():
        for path in sorted(DATA_DIR.glob('*.RData')):
            role = derive_dataset_role(path.name)
            dataset_file = RawDatasetFile.query.filter_by(file_name=path.name).first()
            if not dataset_file:
                dataset_file = RawDatasetFile(
                    file_name=path.name,
                    file_path=str(path),
                    file_size_bytes=path.stat().st_size,
                    dataset_role=role,
                )
                db.session.add(dataset_file)
                db.session.commit()
            frames = load_rdata_file(str(path))
            for name, df in frames.items():
                df = select_variable_columns(df)
                df = normalize_tep_dataframe(df, role)
                for run_key, group in df.groupby(['run_id', 'fault_id']):
                    run_id_value, fault_id_value = run_key
                    run_name = f'{role}-{fault_id_value}-{run_id_value}'
                    tep_run = TepRun.query.filter_by(dataset_file_id=dataset_file.id, run_id=run_name).first()
                    if not tep_run:
                        tep_run = TepRun(
                            dataset_file_id=dataset_file.id,
                            run_id=run_name,
                            dataset_role=role,
                            fault_id=int(fault_id_value) if fault_id_value is not None else 0,
                            fault_label='fault_free' if int(fault_id_value) == 0 else f'fault_{int(fault_id_value)}',
                            is_faulty=int(fault_id_value) != 0,
                            row_count=len(group),
                            variable_count=len(group['variable_name'].unique()),
                        )
                        db.session.add(tep_run)
                        db.session.flush()
                        variable_names = group['variable_name'].unique()
                        variables = {}
                        for name in variable_names:
                            variable = SensorVariable.query.filter_by(variable_name=name).first()
                            if not variable:
                                variable = SensorVariable(variable_name=name, display_name=name, component_key='industrial_process')
                                db.session.add(variable)
                                db.session.flush()
                            variables[name] = variable
                        observations = []
                        for _, row in group.iterrows():
                            observations.append(SensorObservation(
                                run_id=tep_run.id,
                                time_step=int(row['time_step']),
                                variable_id=variables[row['variable_name']].id,
                                variable_value=float(row['variable_value']),
                            ))
                        db.session.bulk_save_objects(observations)
                        db.session.commit()
        # derive thresholds on fault-free training
        training_file = RawDatasetFile.query.filter_by(dataset_role='fault_free_training').first()
        if training_file:
            runs = TepRun.query.filter_by(dataset_file_id=training_file.id).all()
            all_values = []
            for run in runs:
                obs = SensorObservation.query.filter_by(run_id=run.id).all()
                if obs:
                    all_values.extend(obs)
            if all_values:
                # fallback: use pandas on raw file instead of query objects
                file_frames = load_rdata_file(str(Path(training_file.file_path)))
                df = list(file_frames.values())[0]
                df = select_variable_columns(df)
                thresholds = derive_thresholds(df)
                for _, row in thresholds.iterrows():
                    var = SensorVariable.query.filter_by(variable_name=row['variable_name']).first()
                    if var:
                        stat = VariableStatistic.query.filter_by(variable_id=var.id, derived_from_role='fault_free_training').first()
                        if not stat:
                            stat = VariableStatistic(variable_id=var.id,
                                baseline_mean=row['baseline_mean'],
                                baseline_std=row['baseline_std'],
                                q001=row['q001'],
                                q005=row['q005'],
                                q025=row['q025'],
                                q500=row['q500'],
                                q975=row['q975'],
                                q995=row['q995'],
                                q999=row['q999'],
                                warning_low=row['warning_low'],
                                warning_high=row['warning_high'],
                                critical_low=row['critical_low'],
                                critical_high=row['critical_high'],
                                derived_from_role='fault_free_training',
                            )
                            db.session.add(stat)
                db.session.commit()
    print('TEP ingestion complete.')


if __name__ == '__main__':
    ingest()
