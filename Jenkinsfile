pipeline {
    agent any

    stages {
        stage('Build') {
            steps {
                echo '=== Etapa Build: Preparando entorno Python y compilando ==='
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                    python3 -m py_compile app.py
                '''
            }
        }

        stage('Test') {
            steps {
                echo '=== Etapa Test: Ejecutando pruebas unitarias ==='
                sh '''
                    . venv/bin/activate
                    pytest --junitxml=test-results.xml
                '''
            }
            post {
                always {
                    junit 'test-results.xml'
                }
            }
        }

        stage('Analyze') {
            steps {
                echo '=== Etapa Analyze: Analisis estatico con SonarQube ==='
                script {
                    def scannerHome = tool 'SonarScanner'
                    withSonarQubeEnv('SonarQube') {
                        sh """
                            ${scannerHome}/bin/sonar-scanner \
                              -Dsonar.projectKey=flask-devsecops-ef11 \
                              -Dsonar.projectName="Flask DevSecOps EF11" \
                              -Dsonar.sources=. \
                              -Dsonar.exclusions=venv/**,dependency-check-report/**,zap-report.html \
                              -Dsonar.host.url=\$SONAR_HOST_URL \
                              -Dsonar.token=\$SONAR_AUTH_TOKEN
                        """
                    }
                }
            }
        }

        stage('Deploy') {
            steps {
                echo '=== Etapa Deploy: Desplegando app Flask en puerto 5000 ==='
                sh '''
                    pkill -f "python3 app.py" || true
                    sleep 2
                    BUILD_ID=dontKillMe nohup ./venv/bin/python3 app.py > app.log 2>&1 &
                    sleep 4
                    curl -f "http://localhost:5000/hello?name=TEST"
                '''
            }
        }

        stage('Security Test') {
            steps {
                echo '=== Etapa Security Test (1/2): OWASP Dependency-Check 12.2.2 ==='
                sh 'mkdir -p dependency-check-report'
                withCredentials([string(credentialsId: 'nvd-api-key', variable: 'NVD_API_KEY')]) {
                    dependencyCheck(
                        odcInstallation: 'DP-Check-12',
                        additionalArguments: "--project \"Flask DevSecOps EF11\" --scan . --enableExperimental --disableOssIndex --nvdApiKey ${NVD_API_KEY} --nvdApiDelay 1000 --format HTML --format XML --out dependency-check-report"
                    )
                }
                dependencyCheckPublisher pattern: 'dependency-check-report/dependency-check-report.xml'

                echo '=== Etapa Security Test (2/2): Escaneo dinamico con OWASP ZAP ==='
                sh '''
                    curl -sG "http://zap:8090/JSON/core/action/accessUrl/" --data-urlencode "url=http://jenkins:5000/"
                    curl -sG "http://zap:8090/JSON/core/action/accessUrl/" --data-urlencode "url=http://jenkins:5000/hello?name=TEST"

                    curl -sG "http://zap:8090/JSON/spider/action/scan/" --data-urlencode "url=http://jenkins:5000"
                    sleep 6

                    SCAN_ID=$(curl -sG "http://zap:8090/JSON/ascan/action/scan/" \
                      --data-urlencode "url=http://jenkins:5000/hello?name=TEST" \
                      --data-urlencode "recurse=true" | sed -n 's/.*"scan":"\\([0-9]*\\)".*/\\1/p')
                    echo "ZAP Active Scan ID: ${SCAN_ID:-0}"

                    for i in $(seq 1 60); do
                        STATUS=$(curl -s "http://zap:8090/JSON/ascan/view/status/?scanId=${SCAN_ID:-0}" | sed -n 's/.*"status":"\\([0-9]*\\)".*/\\1/p')
                        echo "Progreso ZAP Active Scan: ${STATUS:-0}%"
                        [ "$STATUS" = "100" ] && break
                        sleep 3
                    done

                    curl -s "http://zap:8090/OTHER/core/other/htmlreport/" -o zap-report.html
                    ls -lh zap-report.html dependency-check-report/
                '''
            }
        }
    }

    

    post {
        always {
            archiveArtifacts artifacts: 'dependency-check-report/*, zap-report.html', allowEmptyArchive: true
        }
        success {
            echo 'Pipeline DevSecOps EF11 finalizado correctamente.'
        }
        failure {
            echo 'Pipeline finalizado con alertas o errores. Revisar reportes y consola.'
        }
    }
}